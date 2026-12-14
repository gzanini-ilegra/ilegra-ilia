import shutil
import json
import sys
import tempfile
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from validate_vendor_skills import validate_vendor_skills


class VendorPackageTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name) / 'independent-plugin-copy'
        for name in ('skills', 'capabilities'):
            shutil.copytree(ROOT / name, self.root / name)

    def test_vendor_skills_are_self_contained_in_package_copy(self):
        result = validate_vendor_skills(self.root)
        lock = json.loads((self.root / 'capabilities/upstream.lock.json').read_text(encoding='utf-8'))
        self.assertEqual(len(result['names']), len(lock['dependencies']))
        expected = sum(len(e['files']) for e in lock['dependencies']) + sum(len(e['files']) for e in lock['shared_dependencies']) + len(lock['supporting_reference_files'])
        self.assertEqual(result['upstream_files_verified'], expected)

    def test_changed_upstream_skill_is_rejected(self):
        lock = json.loads((self.root / 'capabilities/upstream.lock.json').read_text(encoding='utf-8'))
        folder = next(e['package_path'] for e in lock['dependencies'] if e['id'] == 'azure-data-factory')
        path = self.root / folder / 'SKILL.md'
        path.write_text(path.read_text(encoding='utf-8') + '\nChanged\n', encoding='utf-8')
        with self.assertRaisesRegex(ValueError, 'Upstream content changed'):
            validate_vendor_skills(self.root)


if __name__ == '__main__':
    unittest.main()
