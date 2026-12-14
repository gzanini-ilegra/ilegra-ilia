import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HOOKS = ROOT / "scripts" / "hooks"
sys.path.insert(0, str(HOOKS))
from guard_git import changes_branches  # noqa: E402


def run(script, event, skills=(), args=()):
    with tempfile.TemporaryDirectory() as tmp:
        transcript = Path(tmp) / "t.jsonl"
        transcript.write_text("\n".join(json.dumps({"message": {"content": [
            {"type": "tool_use", "name": "Skill", "input": {"skill": f"ilia:{s}"}}]}}) for s in skills), encoding="utf-8")
        event = {**event, "transcript_path": str(transcript)}
        out = subprocess.run([sys.executable, str(HOOKS / script), *args], input=json.dumps(event),
                             capture_output=True, text=True, timeout=30)
    return json.loads(out.stdout)["hookSpecificOutput"] if out.stdout.strip() else None


class SkillRouterTest(unittest.TestCase):
    def test_points_to_pyspark_skills(self):
        out = run("skill_router.py", {"prompt": "Cria um notebook PySpark com MERGE em Delta"})
        self.assertIn("ilia:databricks-pyspark-batch", out["additionalContext"])
        self.assertNotIn("azure-databricks", out["additionalContext"])  # índice da plataforma só para a plataforma
        self.assertNotIn("ilia-isolar-git", out["additionalContext"])

    def test_platform_topics_point_to_databricks_index(self):
        out = run("skill_router.py", {"prompt": "o cluster do job está com runtime antigo"})
        self.assertIn("ilia:azure-databricks", out["additionalContext"])

    def test_development_requests_make_loading_mandatory(self):
        dev = run("skill_router.py", {"prompt": "Crie a pipeline de carga no ADF para vendas"})["additionalContext"]
        self.assertIn("obrigatório", dev)
        self.assertIn("ilia:adf-authoring", dev)
        self.assertNotIn("ignore as que", dev)
        question = run("skill_router.py", {"prompt": "o que é uma linked service no ADF?"})["additionalContext"]
        self.assertNotIn("obrigatório", question)
        self.assertIn("ilia:adf-authoring", question)

    def test_adf_json_uses_curated_skill_and_platform_uses_index(self):
        dev = run("skill_router.py", {"prompt": "Adicione retry e uma Fail activity na pipeline do ADF"})["additionalContext"]
        self.assertIn("ilia:adf-authoring", dev)
        self.assertNotIn("azure-data-factory", dev)  # índice da plataforma só para a plataforma
        platform = run("skill_router.py", {"prompt": "o self-hosted integration runtime do ADF está offline"})["additionalContext"]
        self.assertIn("ilia:azure-data-factory", platform)

    def test_synapse_views_use_curated_skill_and_platform_uses_index(self):
        dev = run("skill_router.py", {"prompt": "Crie a view no Synapse sobre a tabela Delta da curated"})["additionalContext"]
        self.assertIn("ilia:synapse-serverless-sql", dev)
        self.assertNotIn("azure-synapse-analytics", dev)
        external = run("skill_router.py", {"prompt": "escreva a external table com OPENROWSET"})["additionalContext"]
        self.assertIn("ilia:synapse-serverless-sql", external)
        platform = run("skill_router.py", {"prompt": "o dedicated SQL pool do workspace do Synapse"})["additionalContext"]
        self.assertIn("ilia:azure-synapse-analytics", platform)

    def test_skips_loaded_skills_and_small_talk(self):
        self.assertIsNone(run("skill_router.py", {"prompt": "crie a branch da tarefa"}, skills=["ilia-isolar-git"]))
        self.assertIsNone(run("skill_router.py", {"prompt": "olá, tudo bem?"}))

    def test_routing_names_only_existing_skills(self):
        names = {p.parent.name for p in (ROOT / "skills").rglob("SKILL.md")}
        routing = json.loads((ROOT / "capabilities" / "skill-routing.json").read_text(encoding="utf-8"))
        for rule in routing["rules"]:
            self.assertTrue(set(rule["skills"]) <= names, rule["id"])

    def test_silent_when_hooks_are_disabled(self):
        import os
        out = subprocess.run([sys.executable, str(HOOKS / "skill_router.py")], timeout=30, capture_output=True, text=True,
                             input=json.dumps({"prompt": "sprint atual do notebook pyspark", "transcript_path": ""}),
                             env={**os.environ, "ILIA_HOOKS": "off"})
        self.assertEqual(out.stdout.strip(), "")

    def test_fails_open_on_bad_input(self):
        out = subprocess.run([sys.executable, str(HOOKS / "skill_router.py")], input="not json",
                             capture_output=True, text=True, timeout=30)
        self.assertEqual(out.returncode, 0)
        self.assertEqual(out.stdout.strip(), "")


class GitGuardTest(unittest.TestCase):
    def test_read_only_and_commit_pass(self):
        for cmd in ("git status", "git branch --list", "git branch -a", "git worktree list", "git log -1",
                    "git diff", "git commit -m x", "git branch --show-current"):
            self.assertFalse(changes_branches(cmd), cmd)

    def test_branch_operations_are_caught(self):
        for cmd in ("git switch -c x", "git checkout -b x", "git checkout main", "git merge x", "git branch novo",
                    "git branch -D x", "git worktree add ../x", "git stash", "git reset --hard", "git -C /r switch main"):
            self.assertTrue(changes_branches(cmd), cmd)

    def test_messages_and_searches_that_cite_git_pass(self):
        for cmd in ('git commit -m "docs: quando usar git merge"', 'grep -rn "git switch" docs'):
            self.assertFalse(changes_branches(cmd), cmd)
        self.assertTrue(changes_branches('git commit -m "x" && git switch main'))

    def test_denies_without_skill_and_allows_with_it(self):
        event = {"tool_input": {"command": "git switch -c tarefa"}}
        self.assertEqual(run("guard_git.py", event)["permissionDecision"], "deny")
        self.assertIsNone(run("guard_git.py", event, skills=["ilia-isolar-git"]))


class PluginHooksTest(unittest.TestCase):
    def test_plugin_ships_the_same_hooks(self):
        plugin = json.loads((ROOT / "hooks" / "hooks.json").read_text(encoding="utf-8"))["hooks"]
        project = json.loads((ROOT / ".claude" / "settings.json").read_text(encoding="utf-8"))["hooks"]
        self.assertEqual(set(plugin), set(project))
        commands = [h["command"] for groups in plugin.values() for g in groups for h in g["hooks"]]
        self.assertTrue(all("${CLAUDE_PLUGIN_ROOT}" in c and c.endswith("--plugin") for c in commands))


class CodexHooksTest(unittest.TestCase):
    def codex_run(self, script, event, transcript_lines=()):
        with tempfile.TemporaryDirectory() as tmp:
            transcript = Path(tmp) / "rollout.jsonl"
            transcript.write_text("\n".join(json.dumps(x) for x in transcript_lines), encoding="utf-8")
            out = subprocess.run([sys.executable, str(HOOKS / script)], input=json.dumps({**event, "transcript_path": str(transcript)}),
                                 capture_output=True, text=True, timeout=30)
        return json.loads(out.stdout)["hookSpecificOutput"] if out.stdout.strip() else None

    def test_apply_patch_notebook_needs_skill(self):
        patch = "*** Begin Patch\n*** Add File: notebooks/carga.py\n+from pyspark.sql import functions as F\n*** End Patch"
        event = {"tool_name": "apply_patch", "tool_input": {"command": patch}}
        self.assertEqual(self.codex_run("require_skills.py", event)["permissionDecision"], "deny")
        read = {"payload": {"type": "custom_tool_call", "input": "exec_command({cmd:\"Get-Content 'C:\\\\x\\\\skills\\\\databricks-pyspark-batch\\\\SKILL.md'\"})"}}
        self.assertIsNone(self.codex_run("require_skills.py", event, [read]))

    def test_skill_listing_does_not_count_as_loaded(self):
        listing = {"payload": {"type": "message", "content": "- ilia:ilia-isolar-git: x (file: r1/ilia-isolar-git/SKILL.md)"}}
        event = {"tool_name": "Bash", "tool_input": {"command": ["git", "switch", "-c", "x"]}}
        self.assertEqual(self.codex_run("guard_git.py", event, [listing])["permissionDecision"], "deny")

    def test_codex_project_hooks_match_claude_events(self):
        codex = json.loads((ROOT / ".codex" / "hooks.json").read_text(encoding="utf-8"))["hooks"]
        claude = json.loads((ROOT / ".claude" / "settings.json").read_text(encoding="utf-8"))["hooks"]
        self.assertEqual(set(codex), set(claude))
        for groups in codex.values():
            for g in groups:
                for h in g["hooks"]:
                    self.assertIn("$(git rev-parse --show-toplevel)/scripts/hooks/", h["command"])
                    self.assertTrue((ROOT / "scripts" / "hooks" / h["command"].rsplit("/", 1)[1].split('"')[0]).is_file())


class OptionalPluginRoutingTest(unittest.TestCase):
    def route(self, prompt, installed=()):
        import os
        with tempfile.TemporaryDirectory() as home:
            (Path(home) / ".claude/plugins").mkdir(parents=True)
            record = {"version": 2, "plugins": {f"{p}@ilia-local": [] for p in ("ilia", *installed)}}
            (Path(home) / ".claude/plugins/installed_plugins.json").write_text(json.dumps(record), encoding="utf-8")
            env = {**os.environ, "USERPROFILE": home, "HOME": home}
            env.pop("ILIA_HOOKS", None)
            out = subprocess.run([sys.executable, str(HOOKS / "skill_router.py")], timeout=30, capture_output=True,
                                 text=True, encoding="utf-8", env=env,
                                 input=json.dumps({"prompt": prompt, "transcript_path": ""}))
        return json.loads(out.stdout)["hookSpecificOutput"]["additionalContext"]

    def test_asks_before_installing_missing_optional_plugin(self):
        note = self.route("preciso guardar o segredo no Key Vault")
        self.assertIn("ilia-azure-extras", note)
        self.assertIn("pergunte", note)
        self.assertIn("--extras", note)
        self.assertIn("rode só com o sim", note)

    def test_routes_to_optional_skill_when_installed(self):
        note = self.route("preciso guardar o segredo no Key Vault", installed=("ilia-azure-extras",))
        self.assertIn("ilia-azure-extras:azure-key-vault", note)
        self.assertNotIn("--extras", note)

    def test_every_optional_skill_has_a_route(self):
        routing = json.loads((ROOT / "capabilities" / "skill-routing.json").read_text(encoding="utf-8"))
        routed = {s for r in routing["rules"] for s in r["skills"]}
        optional = json.loads((ROOT / "capabilities" / "optional-plugins.json").read_text(encoding="utf-8"))
        for plugin in optional["plugins"]:
            self.assertTrue(set(plugin["skills"]) <= routed, plugin["name"])


class TranscriptCacheTest(unittest.TestCase):
    def test_incremental_read_sees_new_and_partial_lines(self):
        sys.path.insert(0, str(HOOKS))
        from hook_common import loaded_skills

        def skill(name):
            return json.dumps({"message": {"content": [{"type": "tool_use", "name": "Skill", "input": {"skill": f"ilia:{name}"}}]}})

        with tempfile.TemporaryDirectory() as tmp:
            transcript = Path(tmp) / "t.jsonl"
            transcript.write_text(json.dumps({"head": "a" * 600}) + "\n" + skill("ilia-isolar-git") + "\n", encoding="utf-8")
            self.assertEqual(loaded_skills(str(transcript)), {"ilia-isolar-git"})
            with transcript.open("a", encoding="utf-8") as handle:
                handle.write(skill("azure-data-factory"))  # linha final ainda sem quebra
            self.assertEqual(loaded_skills(str(transcript)), {"ilia-isolar-git", "azure-data-factory"})
            transcript.write_text(json.dumps({"head": "b" * 600}) + "\n", encoding="utf-8")  # reescrito: relê do zero
            self.assertEqual(loaded_skills(str(transcript)), set())
