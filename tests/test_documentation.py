import shutil
import sys
import tempfile
from pathlib import Path
import unittest

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
from update_documentation import check,update


class DocumentationMaintenanceTests(unittest.TestCase):
    def test_source_change_requires_documentation_refresh(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)/'source'
            shutil.copytree(ROOT,root,ignore=shutil.ignore_patterns('dist','.git','__pycache__'))
            update(root)
            script=root/'scripts/new_helper.py'
            script.write_text('"""A new package helper."""\n',encoding='utf-8')
            with self.assertRaisesRegex(ValueError,'stale'):
                check(root)
            update(root)
            self.assertEqual(check(root)['status'],'current')

    def test_document_covers_every_skill_and_its_entrypoint(self):
        import json
        text=(ROOT/'DOCUMENTACAO.md').read_text(encoding='utf-8')
        for entry in json.loads((ROOT/'skills/index.json').read_text(encoding='utf-8'))['skills']:
            self.assertIn(']('+entry['source_entrypoint']+')',text)
