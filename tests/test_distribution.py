import json
from pathlib import Path
import shutil
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from build_plugin_distribution import build


class DistributionTests(unittest.TestCase):
    def test_grouped_source_builds_complete_portable_plugin(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / 'source'
            shutil.copytree(ROOT, source, ignore=shutil.ignore_patterns('dist', '__pycache__', '.git', 'worktrees'))
            worktree = source / '.claude/worktrees/outra-tarefa'
            worktree.mkdir(parents=True)
            (worktree / 'AGENTS.md').write_text('checkout de outra tarefa', encoding='utf-8')
            dest, validation = build(source)
            self.assertFalse((dest / '.claude/worktrees').exists())
            self.assertTrue((dest / '.claude/settings.json').is_file())
            optional = {s for p in json.loads((source / 'capabilities/optional-plugins.json').read_text(encoding='utf-8'))['plugins'] for s in p['skills']}
            expected = len(json.loads((source / 'skills/index.json').read_text(encoding='utf-8'))['skills']) - len(optional)
            self.assertEqual(len(validation['skills']), expected)
            deps = json.loads((source / 'capabilities/upstream.lock.json').read_text(encoding='utf-8'))['dependencies']
            expected_files = sum(len(e['files']) for e in deps if e['id'] not in optional) + len(json.loads((source / 'capabilities/upstream.lock.json').read_text(encoding='utf-8'))['supporting_reference_files'])
            self.assertEqual(validation['upstream_files_verified'], expected_files)
            extras = source / 'dist/ilia-azure-extras'
            self.assertEqual(sorted(p.parent.name for p in (extras / 'skills').glob('*/SKILL.md')), sorted(optional))
            self.assertEqual(validation['optional_plugins']['ilia-azure-extras']['skills'], sorted(optional))
            self.assertFalse(optional & {p.parent.name for p in (dest / 'skills').glob('*/SKILL.md')})
            self.assertEqual((source / 'skills/generalistas/azure-functions/SKILL.md').read_bytes(),
                             (extras / 'skills/azure-functions/SKILL.md').read_bytes())
            self.assertEqual(len(json.loads((dest / '.claude-plugin/marketplace.json').read_text(encoding='utf-8'))['plugins']), 1)
            self.assertEqual(len(list((dest / 'skills').glob('*/SKILL.md'))), expected)
            self.assertEqual(len(list((dest / 'skills').rglob('SKILL.md'))), expected)
            self.assertTrue((source / 'skills/procedimentos/tke/ilia-engenharia-tke/SKILL.md').is_file())
            self.assertTrue((source / 'skills/coordenacao/ilia/SKILL.md').is_file())
            original = source / 'skills/generalistas/azure-data-factory/SKILL.md'
            self.assertEqual(original.read_bytes(), (dest / 'skills/azure-data-factory/SKILL.md').read_bytes())
            lock = json.loads((dest / 'capabilities/upstream.lock.json').read_text(encoding='utf-8'))
            self.assertEqual(lock['shared_dependencies'], [])
            claude = json.loads((dest / '.claude-plugin/plugin.json').read_text(encoding='utf-8'))
            self.assertEqual(claude['version'], json.loads((dest / 'plugin.json').read_text(encoding='utf-8'))['version'])
            self.assertEqual(json.loads((dest / '.claude-plugin/marketplace.json').read_text(encoding='utf-8'))['plugins'][0]['source'], './')
            roles = sorted(p.stem.replace('_', '-') for p in (source / '.codex/agents').glob('*.toml'))
            self.assertEqual(sorted(p.stem for p in (dest / 'agents').glob('*.md')), roles)
            self.assertEqual(len(roles), 5)
            self.assertTrue((dest / 'agents/analista-demanda.md').read_text(encoding='utf-8').startswith('---\nname: analista-demanda\n'))
            # Rebuild only replaces this builder's own marked distribution directory.
            rebuilt, repeated = build(source)
            self.assertEqual(rebuilt, dest)
            self.assertEqual(repeated['skills'], validation['skills'])


if __name__ == '__main__':
    unittest.main()
