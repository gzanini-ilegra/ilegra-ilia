import sys
from pathlib import Path
import unittest
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from secret_guard import inspect_text, forbidden_path, require_clean


class SecretGuardTests(unittest.TestCase):
    def test_finding_does_not_contain_matched_value(self):
        value = 'unit-test-only-' + 'x' * 28
        result = inspect_text('client_secret = "' + value + '"')
        self.assertEqual(result, [{'line': 1, 'rule': 'credential_literal'}])
        self.assertNotIn(value, str(result))

    def test_credential_files_are_blocked(self):
        for path in ['.env', '.env.production', '.azure/cache.json', '.databrickscfg', 'key.pfx']:
            self.assertTrue(forbidden_path(path))
        self.assertFalse(forbidden_path('.env.example'))

    def test_private_key_is_detected_without_copying_key(self):
        self.assertEqual(inspect_text('-----' + 'BEGIN PRIVATE KEY' + '-----'), [{'line': 1, 'rule': 'private_key'}])

    def test_nonsecret_identifiers_and_synthetic_examples_are_allowed(self):
        self.assertEqual(inspect_text('tenant_id = "00000000-0000-0000-0000-000000000001"'), [])
        self.assertEqual(inspect_text('client_secret = "synthetic-' + 'x' * 28 + '"'), [])


class BuildCredentialFileTests(unittest.TestCase):
    def test_credential_file_blocks_build_without_reading_its_contents(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            value = 'unit-test-value-' + 'x' * 25
            (root / '.env').write_text(value, encoding='utf-8')
            with self.assertRaises(ValueError) as raised:
                require_clean(root)
            self.assertNotIn(value, str(raised.exception))
            self.assertIn('credential_file', str(raised.exception))
