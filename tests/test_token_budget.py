import contextlib
import io
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import token_budget


class TokenBudgetTests(unittest.TestCase):
    def test_report_covers_every_skill_and_agent(self):
        data = token_budget.report(ROOT)
        total = len(json.loads((ROOT / 'skills/index.json').read_text(encoding='utf-8'))['skills'])
        optional = sum(p['skills'] for p in data['optional_plugins'].values())
        self.assertGreater(optional, 0)
        expected = total - optional  # o catálogo fixo é o do plugin principal; os opcionais aparecem à parte
        self.assertEqual(data['skill_catalog']['skills'], expected)
        self.assertGreater(data['skill_catalog']['tokens'], 0)
        self.assertEqual(sum(c['skills'] for c in data['skill_catalog']['by_category'].values()), expected)
        self.assertEqual(data['subagent_listing']['agents'], len(list((ROOT / '.codex/agents').glob('*.toml'))))
        self.assertGreater(data['always_on_in_project_folder']['AGENTS.md'], 0)
        self.assertEqual(len(data['loaded_when_used']['largest_skills']), 8)

    def test_command_line_prints_text_and_json(self):
        for argv in ([], ['--json']):
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                self.assertEqual(token_budget.main(argv), 0)
            self.assertIn('skill_catalog' if argv else 'Custo fixo estimado', out.getvalue())

    def test_frontmatter_ignores_nested_metadata_and_unquotes_values(self):
        fields = token_budget.parse_frontmatter(
            '---\nname: "demo"\ndescription: >-\n  first line\n  second line\ncompatibility: needs network\n'
            'metadata:\n  generator: "x/1.0"\n---\nBody\n')
        self.assertEqual(token_budget.clean_scalar(fields['description']), 'first line second line')
        self.assertEqual(fields['name'].strip('"'), 'demo')
        self.assertEqual(fields['compatibility'], 'needs network')
        plain = token_budget.parse_frontmatter('---\nname: demo\ndescription: "Use when X."\nmetadata:\n  a: b\n---\n')
        self.assertEqual(token_budget.clean_scalar(plain['description']), 'Use when X.')


if __name__ == '__main__':
    unittest.main()
