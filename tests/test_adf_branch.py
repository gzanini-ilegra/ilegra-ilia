import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts" / "devops"))
sys.path.insert(0, str(ROOT / "scripts" / "hooks"))
from adf_branch import Recusado, conferir, montar_push  # noqa: E402
from guard_git import unsafe_branch_creation  # noqa: E402

MAIN = "443334e0" + "a" * 32


def diff(*changes, behind=0):
    return {"changes": [{"item": {"path": p}, "changeType": t} for p, t in changes], "behindCount": behind}


class MontarPushTest(unittest.TestCase):
    def test_commit_sempre_tem_a_base_como_pai(self):
        body = montar_push("x", MAIN, {"/pipeline/a.json": "{}"}, set(), "msg")
        self.assertEqual(body["commits"][0]["parents"], [MAIN])
        self.assertEqual(body["refUpdates"][0]["oldObjectId"], "0" * 40)
        self.assertEqual(body["commits"][0]["changes"][0]["changeType"], "add")

    def test_arquivo_existente_vira_edicao(self):
        body = montar_push("x", MAIN, {"/pipeline/a.json": "{}"}, {"/pipeline/a.json"}, "msg")
        self.assertEqual(body["commits"][0]["changes"][0]["changeType"], "edit")

    def test_recusa_sem_base(self):
        for base in ("", "0" * 40, None):
            with self.assertRaises(Recusado):
                montar_push("x", base, {"/a": "1"}, set(), "m")


class ConferirTest(unittest.TestCase):
    files = {"/pipeline/a.json", "/dataset/b.json"}

    def test_aceita_branch_correto(self):
        conferir({"parents": [MAIN]}, MAIN, diff(("/pipeline/a.json", "add"), ("/dataset/b.json", "add")), self.files)

    def test_recusa_commit_orfao(self):  # o incidente do PR 1440
        with self.assertRaises(Recusado):
            conferir({"parents": []}, MAIN, diff(("/pipeline/a.json", "add"), ("/dataset/b.json", "add")), self.files)

    def test_recusa_pai_diferente_da_base(self):
        with self.assertRaises(Recusado):
            conferir({"parents": ["b" * 40]}, MAIN, diff(("/pipeline/a.json", "add"), ("/dataset/b.json", "add")), self.files)

    def test_recusa_exclusao(self):
        with self.assertRaises(Recusado):
            conferir({"parents": [MAIN]}, MAIN, diff(("/pipeline/a.json", "add"), ("/dataset/b.json", "add"),
                                                     ("/pipeline/existente.json", "delete")), self.files)

    def test_recusa_diff_diferente_e_branch_atras(self):
        with self.assertRaises(Recusado):
            conferir({"parents": [MAIN]}, MAIN, diff(("/pipeline/a.json", "add")), self.files)
        with self.assertRaises(Recusado):
            conferir({"parents": [MAIN]}, MAIN, diff(("/pipeline/a.json", "add"), ("/dataset/b.json", "add"), behind=1),
                     self.files)


class GuardaBranchTest(unittest.TestCase):
    def test_bloqueia_orfao_e_push_direto(self):
        self.assertIsNotNone(unsafe_branch_creation("git checkout --orphan novo"))
        self.assertIsNotNone(unsafe_branch_creation("git switch --orphan novo"))
        cmd = "python -c \"call(root+'/pushes?api-version=7.1', {'refUpdates': []})\""
        self.assertIsNotNone(unsafe_branch_creation(cmd))
        self.assertIsNotNone(unsafe_branch_creation("x = {'refUpdates': [...]}", "C:/tmp/scratch/push.py"))

    def test_libera_o_script_e_comandos_comuns(self):
        self.assertIsNone(unsafe_branch_creation("python scripts/devops/adf_branch.py --branch x --origem y"))
        self.assertIsNone(unsafe_branch_creation("refUpdates", "C:/r/scripts/devops/adf_branch.py"))
        self.assertIsNone(unsafe_branch_creation("git status && git switch -c feat/x main"))

    def test_hook_nega_mesmo_com_skill_de_git(self):
        hook = ROOT / "scripts" / "hooks" / "guard_git.py"
        event = {"tool_name": "Bash", "tool_input": {"command": "git checkout --orphan zerado"}, "transcript_path": ""}
        out = subprocess.run([sys.executable, str(hook)], input=json.dumps(event), capture_output=True, text=True,
                             timeout=30)
        self.assertEqual(json.loads(out.stdout)["hookSpecificOutput"]["permissionDecision"], "deny")
        event = {"tool_name": "Write", "tool_input": {"file_path": "C:/tmp/p.py", "content": "body={'refUpdates':[]}"},
                 "transcript_path": ""}
        out = subprocess.run([sys.executable, str(hook)], input=json.dumps(event), capture_output=True, text=True,
                             timeout=30)
        self.assertEqual(json.loads(out.stdout)["hookSpecificOutput"]["permissionDecision"], "deny")


if __name__ == "__main__":
    unittest.main()
