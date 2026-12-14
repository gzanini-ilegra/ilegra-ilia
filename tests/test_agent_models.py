import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from build_plugin_distribution import build_claude_agents, load_agent_models


def frontmatter(path):
    return path.read_text(encoding='utf-8').split('\n---\n', 1)[0]


class AgentModelTests(unittest.TestCase):
    def copy_roles(self, tmp):
        root = Path(tmp) / 'source'
        (root / '.claude-plugin').mkdir(parents=True)
        shutil.copytree(ROOT / '.codex', root / '.codex')
        return root

    def test_each_role_gets_its_configured_model(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = self.copy_roles(tmp)
            shutil.copy(ROOT / '.claude-plugin/agent-models.json', root / '.claude-plugin/agent-models.json')
            dest = Path(tmp) / 'dist'
            dest.mkdir()
            build_claude_agents(root, dest)
            configured = json.loads((ROOT / '.claude-plugin/agent-models.json').read_text(encoding='utf-8'))['models']
            self.assertEqual(len(configured), 5)
            for role, model in configured.items():
                head = frontmatter(dest / 'agents' / (role + '.md'))
                self.assertIn(f'\nmodel: {model}', head)
                self.assertTrue(head.startswith(f'---\nname: {role}\ndescription: '))

    def test_without_a_mapping_agents_keep_the_session_model(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = self.copy_roles(tmp)
            dest = Path(tmp) / 'dist'
            dest.mkdir()
            build_claude_agents(root, dest)
            self.assertNotIn('model:', frontmatter(dest / 'agents/analista-demanda.md'))

    def test_unknown_role_or_model_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / '.claude-plugin').mkdir()
            path = root / '.claude-plugin/agent-models.json'
            path.write_text(json.dumps({'models': {'ghost-role': 'sonnet'}}), encoding='utf-8')
            with self.assertRaisesRegex(ValueError, 'unknown roles'):
                load_agent_models(root, {'analista-demanda'})
            path.write_text(json.dumps({'models': {'analista-demanda': 'gpt-9'}}), encoding='utf-8')
            with self.assertRaisesRegex(ValueError, 'invalid models'):
                load_agent_models(root, {'analista-demanda'})
            path.write_text(json.dumps({'models': {'analista-demanda': 'claude-sonnet-5'}}), encoding='utf-8')
            self.assertEqual(load_agent_models(root, {'analista-demanda'}), {'analista-demanda': 'claude-sonnet-5'})


if __name__ == '__main__':
    unittest.main()
