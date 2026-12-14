import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts" / "hooks"))
sys.path.insert(0, str(ROOT / "scripts" / "security"))
from guard_data_access import decide  # noqa: E402
from schema_probe import Refused, check_result, classify  # noqa: E402


def bash(cmd):
    return decide({"tool_name": "Bash", "tool_input": {"command": cmd}})


class SchemaProbeTest(unittest.TestCase):
    def test_schema_queries_pass(self):
        for sql in (
            "SELECT column_name, data_type FROM information_schema.columns WHERE table_name = 'vendas'",
            "select * from tke_dev.information_schema.columns where table_schema='landing';",
            "SELECT c.name, t.name FROM sys.columns c JOIN sys.types t ON c.user_type_id = t.user_type_id",
            "SELECT Name, Type FROM %Dictionary.CompiledProperty WHERE parent = 'SQLUser.Pedido'",
            "SELECT * FROM system.information_schema.tables",
            "DESCRIBE TABLE tke.curated.vendas", "DESCRIBE DETAIL tke.curated.vendas",
            "SHOW TABLES IN tke.landing", "SHOW CREATE TABLE tke.curated.vendas",
        ):
            self.assertEqual(classify(sql), "schema", sql)

    def test_counts_pass(self):
        for sql in ("SELECT COUNT(*) FROM dbo.Pedidos",
                    "select count(1) as total from tke.landing.vendas where dt_carga >= '2026-11-01'",
                    "SELECT COUNT_BIG(*) FROM [dbo].[Pedidos] WHERE Data >= '2026-01-01'"):
            self.assertEqual(classify(sql), "count", sql)

    def test_data_reads_are_refused(self):
        for sql in (
            "SELECT * FROM dbo.Pedidos", "SELECT TOP 10 * FROM dbo.Pedidos", "SELECT nome FROM clientes",
            "SELECT COUNT(*), cliente FROM vendas GROUP BY cliente",
            "SELECT COUNT(*) FROM vendas WHERE id IN (SELECT id FROM clientes)",
            "SELECT * FROM information_schema.columns, dbo.Clientes",
            "SELECT * FROM information_schema.columns JOIN dbo.Clientes ON 1=1",
            "SELECT * FROM information_schema.columns UNION SELECT nome, 1, 2 FROM clientes",
            "SELECT * FROM information_schema.columns; SELECT * FROM clientes",
            "SELECT * FROM csv.`abfss://landing@x.dfs.core.windows.net/a.csv`",
            "SELECT * FROM read_files('abfss://landing/a.csv')",
            "DESCRIBE TABLE EXTENDED tke.curated.vendas", "DESCRIBE HISTORY tke.curated.vendas",
            "DELETE FROM vendas", "SELECT * INTO copia FROM information_schema.columns", "",
        ):
            with self.assertRaises(Refused, msg=sql):
                classify(sql)

    def test_count_result_must_be_one_number(self):
        self.assertEqual(check_result("count", ["c"], [[42]]), {"count": 42})
        for rows in ([[1], [2]], [[1, "x"]], [["João"]]):
            with self.assertRaises(Refused):
                check_result("count", ["c"], rows)

    def test_cli_refuses_before_connecting(self):
        out = subprocess.run([sys.executable, str(ROOT / "scripts" / "security" / "schema_probe.py"),
                              "--backend", "odbc", "--dsn", "nao-existe", "--sql", "SELECT * FROM clientes"],
                             capture_output=True, text=True, timeout=30)
        self.assertEqual(out.returncode, 2)
        self.assertEqual(json.loads(out.stdout)["status"], "refused")


class DataGuardTest(unittest.TestCase):
    def test_reading_data_files_is_blocked(self):
        self.assertTrue(decide({"tool_name": "Read", "tool_input": {"file_path": "C:/dados/vendas.csv"}}))
        self.assertTrue(decide({"tool_name": "Read", "tool_input": {"file_path": "/lake/t/_delta_log/0001.json"}}))
        self.assertTrue(decide({"tool_name": "Grep", "tool_input": {"pattern": "x", "glob": "*.csv"}}))
        for cmd in ("cat vendas.csv", "Get-Content C:\\dados\\Clientes.CSV", "Import-Csv .\\a.csv | Select -First 5",
                    "python -c \"import pandas as pd; print(pd.read_csv('a.csv'))\"", "tail -20 dados/x.tsv",
                    "az storage blob download -c landing -n a.csv -f a.csv", "azcopy copy https://x/a.parquet .",
                    "sqlcmd -S srv -Q \"select * from t\"", "Invoke-Sqlcmd -Query 'select 1'",
                    "databricks api post /api/2.0/sql/statements --json @q.json", "head -50 vendas.xlsx",
                    "databricks fs cat dbfs:/tmp/a.csv"):
            self.assertTrue(bash(cmd), cmd)

    def test_schema_header_and_counts_pass(self):
        self.assertIsNone(decide({"tool_name": "Read", "tool_input": {"file_path": "C:/dados/vendas.csv", "limit": 1}}))
        self.assertIsNone(decide({"tool_name": "Read", "tool_input": {"file_path": "tests/fixtures/vendas.csv"}}))
        self.assertIsNone(decide({"tool_name": "Read", "tool_input": {"file_path": "scripts/context_source.py"}}))
        self.assertIsNone(decide({"tool_name": "Grep", "tool_input": {"pattern": "x", "path": "apps"}}))
        for cmd in ("head -n 1 vendas.csv", "Get-Content vendas.csv -TotalCount 1", "wc -l vendas.csv",
                    "ls landing/*.csv", "git status", "python scripts/context_source.py",
                    "python scripts/security/schema_probe.py --backend odbc --dsn Iris --sql \"SELECT COUNT(*) FROM Pedidos\"",
                    "cat tests/fixtures/vendas.csv", "git add tests/test_data_access.py"):
            self.assertIsNone(bash(cmd), cmd)

    def test_plain_searches_that_only_cite_readers_pass(self):
        for cmd in ('grep -rn "spark.read" notebooks/', "rg read_csv scripts", 'git log --grep "read_parquet"',
                    'Select-String -Path nb.py -Pattern "spark.table"', 'git commit -m "usa spark.read em vez de pandas"'):
            self.assertIsNone(bash(cmd), cmd)
        for cmd in ("grep cliente vendas.csv", 'grep x a.py | sqlcmd -Q "select 1"', 'grep "$(sqlcmd -Q x)" a',
                    'grep -n "spark.read" nb.py && python -c "import duckdb"', 'rg --pre ./ler.sh "spark.read"'):
            self.assertTrue(bash(cmd), cmd)

    def test_hook_output_and_fail_open(self):
        hook = ROOT / "scripts" / "hooks" / "guard_data_access.py"
        out = subprocess.run([sys.executable, str(hook)], input=json.dumps({"tool_name": "Bash", "tool_input": {"command": "cat a.csv"}}),
                             capture_output=True, text=True, timeout=30)
        self.assertEqual(json.loads(out.stdout)["hookSpecificOutput"]["permissionDecision"], "ask")
        codex = subprocess.run([sys.executable, str(hook), "--codex"], input=json.dumps({"tool_name": "Bash", "tool_input": {"command": "cat a.csv"}}),
                               capture_output=True, text=True, timeout=30)
        self.assertEqual(json.loads(codex.stdout)["hookSpecificOutput"]["permissionDecision"], "deny")
        bad = subprocess.run([sys.executable, str(hook)], input="not json", capture_output=True, text=True, timeout=30)
        self.assertEqual((bad.returncode, bad.stdout.strip()), (0, ""))


if __name__ == "__main__":
    unittest.main()
