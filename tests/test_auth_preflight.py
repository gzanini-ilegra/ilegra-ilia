import importlib.util
import json
from pathlib import Path
from types import SimpleNamespace
import unittest

path = Path(__file__).resolve().parents[1] / 'scripts/security/azure_auth_preflight.py'
spec = importlib.util.spec_from_file_location('auth_preflight', path)
helper = importlib.util.module_from_spec(spec)
spec.loader.exec_module(helper)


class AuthenticationPreflightTests(unittest.TestCase):
    def test_missing_session_returns_login_guidance_without_attempting_login(self):
        def run(executable, args):
            self.assertNotIn('login', args)
            return SimpleNamespace(returncode=1, stdout='', stderr='Please run az login')
        self.assertEqual(helper.check(run=run, executable='az')['status'], 'login_required')

    def test_wrong_tenant_does_not_request_token_or_switch_context(self):
        calls = []
        def run(executable, args):
            calls.append(args)
            return SimpleNamespace(returncode=0, stdout=json.dumps({'tenantId':'tenant-a','subscriptionId':'sub-a'}), stderr='')
        self.assertEqual(helper.check(expected_tenant='tenant-b', run=run, executable='az')['status'], 'context_mismatch')
        self.assertEqual(len(calls), 1)

    def test_token_output_is_restricted_and_resource_permission_is_not_assumed(self):
        def run(executable, args):
            self.assertNotIn('login', args)
            if args[1] == 'show':
                return SimpleNamespace(returncode=0, stdout=json.dumps({'tenantId':'tenant-a','subscriptionId':'sub-a','accessToken':'synthetic-hidden'}), stderr='')
            self.assertEqual(args[args.index('--resource') + 1], helper.RESOURCES['azure'])
            self.assertNotIn('accessToken', args[args.index('--query') + 1])
            return SimpleNamespace(returncode=0, stdout=json.dumps({'tenant':'tenant-a','expiresOn':'future','accessToken':'synthetic-hidden'}), stderr='')
        result = helper.check('azure', run=run, executable='az')
        self.assertEqual(result['status'], 'authenticated')
        self.assertEqual(result['resource_access'], 'not_tested')
        self.assertNotIn('synthetic-hidden', json.dumps(result))

    def test_expired_session_does_not_repeat_login(self):
        def run(executable, args):
            if args[1] == 'show':
                return SimpleNamespace(returncode=0, stdout=json.dumps({'tenantId':'tenant-a'}), stderr='')
            return SimpleNamespace(returncode=1, stdout='', stderr='synthetic-sensitive-error')
        result = helper.check(run=run, executable='az')
        self.assertEqual(result['status'], 'interactive_authentication_required')
        self.assertNotIn('synthetic-sensitive-error', json.dumps(result))
