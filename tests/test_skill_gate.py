import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HOOK = ROOT / "scripts" / "hooks" / "require_skills.py"


def run(file_path, content, skills=()):
    with tempfile.TemporaryDirectory() as tmp:
        transcript = Path(tmp) / "t.jsonl"
        lines = [json.dumps({"message": {"content": [{"type": "tool_use", "name": "Skill", "input": {"skill": f"ilia:{s}"}}]}}) for s in skills]
        transcript.write_text("\n".join(lines), encoding="utf-8")
        event = {"tool_name": "Write", "transcript_path": str(transcript), "tool_input": {"file_path": file_path, "content": content}}
        out = subprocess.run([sys.executable, str(HOOK)], input=json.dumps(event), capture_output=True, text=True, check=True).stdout
    return json.loads(out)["hookSpecificOutput"]["permissionDecision"] if out.strip() else "allow"


class SkillGateTest(unittest.TestCase):
    def test_notebook_requires_databricks_skill(self):
        self.assertEqual(run("C:/w/deliveries/x/nb.py", "# Databricks notebook source\n"), "deny")
        self.assertEqual(run("C:/w/deliveries/x/nb.py", "# Databricks notebook source\n", ["databricks-pyspark-batch"]), "allow")

    def test_adf_json_requires_adf_skill(self):
        self.assertEqual(run("C:/w/deliveries/x/pipeline/p.json", "{}", ["databricks-pyspark-batch"]), "deny")
        self.assertEqual(run("C:/w/deliveries/x/pipeline/p.json", "{}", ["azure-data-factory"]), "allow")
        self.assertEqual(run("C:/w/deliveries/x/pipeline/p.json", "{}", ["adf-authoring"]), "allow")
        self.assertEqual(run("C:/w/deliveries/x/trigger/t.json", "{}", ["synapse-serverless-sql"]), "deny")

    def test_sql(self):
        self.assertEqual(run("C:/w/x/q.sql", "select 1"), "deny")
        self.assertEqual(run("C:/w/x/vw.sql", "create view v as select 1", ["synapse-serverless-sql"]), "allow")
        self.assertEqual(run("C:/w/x/vw.sql", "create view v as select 1", ["adf-authoring"]), "deny")

    def test_ordinary_and_package_files_pass(self):
        self.assertEqual(run("C:/w/README.md", "texto"), "allow")
        self.assertEqual(run(str(ROOT / "skills/generalistas/x/pipeline/a.json"), "{}"), "allow")
        self.assertEqual(run(str(ROOT / "tests/fixtures/q.sql"), "select 1"), "allow")

    def test_product_repo_scripts_and_tests_are_not_exempt(self):
        self.assertEqual(run("C:/produto/scripts/carga.sql", "select 1"), "deny")
        self.assertEqual(run("C:/produto/tests/nb.ipynb", "{}"), "deny")

    def test_files_written_by_shell_need_the_skill(self):
        def shell(command, skills=()):
            with tempfile.TemporaryDirectory() as tmp:
                transcript = Path(tmp) / "t.jsonl"
                lines = [json.dumps({"message": {"content": [{"type": "tool_use", "name": "Skill", "input": {"skill": s}}]}}) for s in skills]
                transcript.write_text("\n".join(lines), encoding="utf-8")
                event = {"tool_name": "Bash", "transcript_path": str(transcript), "cwd": "C:/produto",
                         "tool_input": {"command": command}}
                out = subprocess.run([sys.executable, str(HOOK)], input=json.dumps(event), capture_output=True, text=True, check=True).stdout
            return json.loads(out)["hookSpecificOutput"]["permissionDecision"] if out.strip() else "allow"
        heredoc = "cat > notebooks/carga.py <<'EOF'\nfrom pyspark.sql import functions as F\nEOF"
        self.assertEqual(shell(heredoc), "deny")
        self.assertEqual(shell(heredoc, ["databricks-pyspark-batch"]), "allow")
        self.assertEqual(shell("Set-Content -Path C:/produto/views/v.sql -Value 'select 1'"), "deny")
        self.assertEqual(shell("echo select 1 | tee -a q.sql"), "deny")
        for ok in ("git status 2>&1", "python -m unittest > out.log", "ls > lista.txt", "cat a.sql"):
            self.assertEqual(shell(ok), "allow", ok)


if __name__ == "__main__":
    unittest.main()
