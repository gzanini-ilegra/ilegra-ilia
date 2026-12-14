import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts" / "hooks"))
sys.path.insert(0, str(ROOT / "scripts" / "security"))
from guard_destructive import decide  # noqa: E402
import task_resources  # noqa: E402

OWN = [
    {"tipo": "branch", "nome": "feat/req123-vendas", "ambiente": "local"},
    {"tipo": "tabela", "nome": "tke_qa.staging.vendas_req123", "ambiente": "qa"},
    {"tipo": "pasta", "nome": "/Workspace/Users/dev/req123/*", "ambiente": "qa"},
    {"tipo": "pipeline", "nome": "PL_REQ123_VENDAS", "ambiente": "qa"},
]


def cmd(command, resources=OWN):
    return decide({"tool_name": "Bash", "tool_input": {"command": command}}, resources)


class DestructiveGuardTest(unittest.TestCase):
    def test_reading_and_creating_pass(self):
        for c in ("git status", "git log --oneline", "git branch --list", "git commit -m x", "git push origin feat/a",
                  "SELECT count(*) FROM tke_qa.curated.vendas", "CREATE TABLE tke_qa.staging.nova (id INT)",
                  "databricks workspace list /Workspace", "az datafactory pipeline show --name PL_X",
                  "python scripts/security/task_resources.py list"):
            self.assertIsNone(cmd(c), c)

    def test_owned_targets_pass(self):
        for c in ("git branch -D feat/req123-vendas", "git push origin --delete feat/req123-vendas",
                  "DROP TABLE IF EXISTS tke_qa.staging.vendas_req123", "TRUNCATE TABLE `tke_qa`.`staging`.`vendas_req123`",
                  "databricks workspace delete /Workspace/Users/dev/req123/nb_vendas",
                  "databricks workspace import /Workspace/Users/dev/req123/nb --file nb.py --overwrite",
                  "az datafactory pipeline delete --factory-name adf-qa -g rg --name PL_REQ123_VENDAS"):
            self.assertIsNone(cmd(c), c)

    def test_foreign_targets_ask(self):
        for c in ("git branch -D main", "git branch -d feat/outra-pessoa", "git push origin :develop",
                  "DROP TABLE tke_qa.curated.vendas", "DELETE FROM tke_qa.staging.clientes WHERE 1=1",
                  "MERGE INTO tke_qa.curated.vendas t USING s ON t.id=s.id",
                  "CREATE OR REPLACE VIEW tke_qa.curated.vw_vendas AS SELECT 1",
                  "databricks workspace delete /Workspace/Shared/nb_vendas",
                  "databricks workspace import /Workspace/Shared/nb --file nb.py --overwrite",
                  "az datafactory pipeline delete --factory-name adf-qa -g rg --name PL_VENDAS",
                  "az storage fs directory delete --file-system curated --name vendas",
                  "df.write.mode('overwrite').saveAsTable('tke_qa.curated.vendas')"):
            self.assertIsNotNone(cmd(c), c)

    def test_broad_effects_always_ask(self):
        for c in ("git reset --hard HEAD~1", "git clean -fd", "git push --force origin feat/req123-vendas",
                  "git checkout -- .", "git stash drop"):
            self.assertIsNotNone(cmd(c), c)

    def test_production_always_asks(self):
        prod = OWN + [{"tipo": "tabela", "nome": "tke_prd.staging.vendas_req123", "ambiente": "qa"}]
        self.assertIn("produção", cmd("DROP TABLE tke_prd.staging.vendas_req123", prod))

    def test_registry_add_asks(self):
        self.assertIsNotNone(cmd("python scripts/security/task_resources.py add --task t --tipo tabela "
                                 "--nome tke_qa.curated.vendas --ambiente qa"))

    def test_chained_command_checks_every_segment(self):
        self.assertIsNotNone(cmd("git branch -D feat/req123-vendas && git branch -D main"))

    def test_plain_searches_and_messages_pass(self):
        for c in ('grep -rn "DROP TABLE" scripts/', "rg 'mode(\"overwrite\")' notebooks", 'git log --grep "reset --hard"',
                  'git commit -m "doc: explica DELETE FROM e MERGE INTO"', 'Select-String -Pattern "TRUNCATE TABLE x" -Path a.sql'):
            self.assertIsNone(cmd(c), c)
        for c in ('grep x a | sqlcmd -Q "DROP TABLE tke_qa.curated.vendas"', 'grep "$(git reset --hard)" a',
                  'grep -n DROP a.sql; DROP TABLE tke_qa.curated.vendas'):
            self.assertIsNotNone(cmd(c), c)


class RegistryTest(unittest.TestCase):
    def test_add_and_list(self):
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            (d / "t1").mkdir()
            (d / "t1" / "task.json").write_text(json.dumps({"id": "t1", "log": []}), encoding="utf-8")
            task_resources.add("t1", "tabela", "tke_qa.staging.x_req1", "qa", deliveries=d)
            task_resources.add("t1", "tabela", "tke_qa.staging.x_req1", "qa", deliveries=d)  # idempotente
            items = task_resources.registered(d)
            self.assertEqual(len(items), 1)
            self.assertTrue(task_resources.owns("TKE_QA.staging.x_req1", items))
            with self.assertRaises(ValueError):
                task_resources.add("t1", "tabela", "tke.curated.x", "prod", deliveries=d)
            with self.assertRaises(ValueError):
                task_resources.add("t1", "pasta", "*", "qa", deliveries=d)

    def test_hook_runs_and_asks(self):
        event = {"tool_name": "Bash", "tool_input": {"command": "git branch -D main"}}
        out = subprocess.run([sys.executable, str(ROOT / "scripts/hooks/guard_destructive.py")],
                             input=json.dumps(event), capture_output=True, text=True, check=True).stdout
        self.assertEqual(json.loads(out)["hookSpecificOutput"]["permissionDecision"], "ask")
        out = subprocess.run([sys.executable, str(ROOT / "scripts/hooks/guard_destructive.py"), "--codex"],
                             input=json.dumps(event), capture_output=True, text=True, check=True).stdout
        self.assertEqual(json.loads(out)["hookSpecificOutput"]["permissionDecision"], "deny")


if __name__ == "__main__":
    unittest.main()
