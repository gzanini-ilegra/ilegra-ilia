import json
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from context_source import resolve_source


class ContextSourceTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.source = self.root / 'source'
        self.cache = self.root / 'plugins/cache/ilia'
        for folder in [self.source, self.cache]:
            (folder / '.ilia').mkdir(parents=True)
            (folder / 'README.md').write_text('ILIA', encoding='utf-8')
            (folder / 'AGENTS.md').write_text('Source instructions', encoding='utf-8')
            (folder / 'clients/tke').mkdir(parents=True)
            (folder / 'clients/tke/context-index.json').write_text('{}', encoding='utf-8')
            self.write_marker(folder, self.source)

    def write_marker(self, folder, source, context='clients/tke'):
        (folder / '.ilia/project.json').write_text(json.dumps({
            'project': 'ILIA', 'source_workspace': str(source), 'context_path': context}), encoding='utf-8')

    def test_checkout_resolves_itself_without_machine_specific_path(self):
        self.write_marker(self.source, '.')
        source, context = resolve_source(self.source)
        self.assertEqual(source, self.source.resolve())
        self.assertEqual(context, (self.source / 'clients/tke').resolve())

    def test_installed_copy_resolves_live_source(self):
        (self.source / 'clients/tke/rule.md').write_text('New rule', encoding='utf-8')
        (self.cache / 'clients/tke/rule.md').write_text('Old cached rule', encoding='utf-8')
        source, context = resolve_source(self.cache)
        self.assertEqual(source, self.source.resolve())
        self.assertEqual((context / 'rule.md').read_text(encoding='utf-8'), 'New rule')

    def test_missing_live_source_does_not_fall_back_to_cache(self):
        self.write_marker(self.cache, self.root / 'missing-source')
        with self.assertRaises(FileNotFoundError):
            resolve_source(self.cache)

    def test_cache_cannot_be_the_maintained_source(self):
        self.write_marker(self.cache, self.cache)
        with self.assertRaises(ValueError):
            resolve_source(self.cache)

    def test_client_context_cannot_escape_source(self):
        self.write_marker(self.cache, self.source, '../another-client')
        with self.assertRaises(ValueError):
            resolve_source(self.cache)


if __name__ == '__main__':
    unittest.main()
