"""Read session metadata and request a token with metadata-only output. Never logs in."""
import argparse
import json
import shutil
import subprocess

class SafeParser(argparse.ArgumentParser):
    def error(self, message):
        print(json.dumps({"status": "invalid_arguments"}))
        raise SystemExit(2)


RESOURCES = {'azure': 'https://management.azure.com/'}


def run_cli(executable, args):
    return subprocess.run([executable, *args], capture_output=True, text=True, timeout=45)


def check(service='azure', expected_tenant=None, expected_subscription=None, run=run_cli, executable=None):
    executable = executable or shutil.which('az')
    if not executable:
        return {'status': 'cli_missing', 'next_step': 'install_azure_cli'}
    try:
        result = run(executable, ['account', 'show', '--query', '{tenantId:tenantId,subscriptionId:id,userName:user.name,userType:user.type}', '--output', 'json', '--only-show-errors'])
        if result.returncode:
            text = result.stderr.lower()
            login = 'az login' in text or 'not logged in' in text
            return {'status': 'login_required' if login else 'cli_context_unavailable',
                    'next_step': 'interactive_browser_login' if login else 'check_cli_installation_and_local_permissions'}
        raw_account = json.loads(result.stdout)
        account = {k: raw_account.get(k) for k in ('tenantId', 'subscriptionId', 'userName', 'userType')}
        if not account.get('tenantId'):
            return {'status': 'cli_context_unavailable'}
        if ((expected_tenant and account.get('tenantId', '').lower() != expected_tenant.lower())
            or (expected_subscription and account.get('subscriptionId', '').lower() != expected_subscription.lower())):
            return {'status': 'context_mismatch', 'account': account, 'next_step': 'confirm_intended_identity_and_scope'}
        result = run(executable, ['account', 'get-access-token', '--resource', RESOURCES[service],
            '--tenant', account['tenantId'], '--query', '{tenant:tenant,expiresOn:expiresOn}', '--output', 'json', '--only-show-errors'])
        if result.returncode:
            return {'status': 'interactive_authentication_required', 'account': account,
                    'next_step': 'interactive_browser_login'}
        metadata = json.loads(result.stdout)
        if metadata.get('tenant') and metadata['tenant'].lower() != account['tenantId'].lower():
            return {'status': 'context_mismatch', 'next_step': 'confirm_intended_identity_and_scope'}
        # Whitelist fields; a changed or mocked CLI must not make us forward arbitrary token fields.
        return {'status': 'authenticated', 'service': service,
                'account': {k:account.get(k) for k in ('tenantId', 'subscriptionId', 'userName', 'userType')},
                'expires_on': metadata.get('expiresOn'), 'resource_access': 'not_tested'}
    except subprocess.TimeoutExpired:
        return {'status': 'preflight_timeout', 'next_step': 'check_connectivity'}
    except Exception:
        return {'status': 'cli_context_unavailable', 'next_step': 'check_cli_installation_and_local_permissions'}


if __name__ == '__main__':
    parser = SafeParser(description=__doc__)
    parser.add_argument('--service', choices=RESOURCES, default='azure')
    parser.add_argument('--expected-tenant-id')
    parser.add_argument('--expected-subscription-id')
    args = parser.parse_args()
    result = check(args.service, args.expected_tenant_id, args.expected_subscription_id)
    print(json.dumps(result))
    raise SystemExit(0 if result['status'] == 'authenticated' else 1)
