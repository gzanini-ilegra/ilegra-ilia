"""Install/refresh only ILIA through the supported Codex and/or Claude Code CLI commands."""
import argparse
import datetime as dt
import json
from pathlib import Path
import shutil
import subprocess
import sys

from validate_plugin import validate
from build_plugin_distribution import build, optional_plugins

ROOT = Path(__file__).resolve().parents[1]
PLUGIN = 'ilia@ilia-local'
CLAUDE_PLUGIN = 'ilia@ilia-local'


def install_codex(args, validation, distribution_validation, distribution, plugin=PLUGIN, optional=False):
    def command(*parts):
        result = subprocess.run([shutil.which('codex'), 'plugin', *parts, '--json'], cwd=ROOT,
                                capture_output=True, text=True, encoding='utf-8')
        if result.returncode:
            raise RuntimeError(f'Codex plugin command failed: {" ".join(parts)}\n{result.stderr.strip()}')
        return json.loads(result.stdout)

    marketplaces = command('marketplace', 'list')['marketplaces']
    existing = next((m for m in marketplaces if m['name'] == 'ilia-local'), None)
    if existing:
        raw = existing['root']
        if raw.startswith('\\\\?\\'):
            raw = raw[4:]
        if Path(raw).resolve() != ROOT:
            raise RuntimeError('ilia-local already points to another location; refusing to replace it')
    else:
        command('marketplace', 'add', str(ROOT))
    before = command('list', '--marketplace', 'ilia-local')
    installed = next((p for p in before.get('installed', []) if p['pluginId'] == plugin), None)
    if optional and not installed and not args.extras:
        return {'skipped': True, 'pluginId': plugin, 'reason': 'opcional; use --extras para instalar'}, None
    if installed and args.refresh:
        command('remove', plugin)
        installed = None
    install_result = command('add', plugin) if not installed else {'alreadyInstalled': True, 'pluginId': plugin}
    after = command('list', '--marketplace', 'ilia-local')
    verified = next((p for p in after.get('installed', []) if p['pluginId'] == plugin), None)
    if not verified or not verified.get('enabled'):
        raise RuntimeError(f'CLI did not confirm {plugin} installed and enabled')
    return install_result, verified


def install_claude(args, plugin=CLAUDE_PLUGIN, optional=False):
    claude = shutil.which('claude')

    def command(*parts, check=True):
        result = subprocess.run([claude, 'plugin', *parts], cwd=ROOT, capture_output=True, text=True, encoding='utf-8')
        if check and result.returncode:
            raise RuntimeError(f'Claude plugin command failed: {" ".join(parts)}\n{(result.stderr or result.stdout).strip()}')
        return result

    listing = command('marketplace', 'list').stdout
    if 'ilia-local' in listing:
        command('marketplace', 'update', 'ilia-local')
    else:
        command('marketplace', 'add', str(ROOT))
    installed = plugin in command('list').stdout
    if optional and not installed and not args.extras:
        return {'skipped': True, 'pluginId': plugin, 'reason': 'opcional; use --extras para instalar'}, None
    if installed and args.refresh:
        command('uninstall', plugin)
        installed = False
    install_result = {'alreadyInstalled': True, 'pluginId': plugin} if installed else \
        {'output': command('install', plugin).stdout.strip(), 'pluginId': plugin}
    if plugin not in command('list').stdout:
        raise RuntimeError(f'Claude Code did not confirm {plugin} installed')
    return install_result, {'pluginId': plugin, 'installed': True}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--refresh', action='store_true', help='Replace the installed ILIA copy after validation')
    parser.add_argument('--host', choices=['codex', 'claude', 'all'], default='codex',
                        help='Which host to install into (default: codex, the previous behavior)')
    parser.add_argument('--extras', action='store_true',
                        help='Also install the optional plugins (capabilities/optional-plugins.json); '
                             'already installed ones are always refreshed')
    args = parser.parse_args()
    hosts = ['codex', 'claude'] if args.host == 'all' else [args.host]
    for host in hosts:
        if not shutil.which(host):
            raise RuntimeError(f'{host} CLI is not on PATH')
    validation = validate(ROOT)
    test_result = subprocess.run([__import__('sys').executable, '-m', 'unittest', 'discover', '-s', 'tests', '-v'], cwd=ROOT)
    if test_result.returncode:
        raise RuntimeError('Context-resolution tests failed; plugin state was not changed')

    distribution, distribution_validation = build(ROOT)

    installs = {}
    if 'codex' in hosts:
        installs['codex'] = install_codex(args, validation, distribution_validation, distribution)
        for name in optional_plugins(ROOT):
            installs['codex:' + name] = install_codex(args, validation, distribution_validation, distribution,
                                                       plugin=f'{name}@ilia-local', optional=True)
    if 'claude' in hosts:
        installs['claude'] = install_claude(args)
        for name in optional_plugins(ROOT):
            installs['claude:' + name] = install_claude(args, plugin=f'{name}@ilia-local', optional=True)
    report = {'checked_at_utc': dt.datetime.now(dt.timezone.utc).isoformat(),
              'validation': validation, 'distribution_validation': distribution_validation, 'distribution_path': str(distribution),
              'installation': {h: r[0] for h, r in installs.items()}, 'verified': {h: r[1] for h, r in installs.items()},
              'note': 'New chats see the new skills. Restart the app if the selector is stale.'}
    report_path = ROOT / 'docs/research/plugin-installation.json'
    report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
    print(json.dumps(report, ensure_ascii=True, indent=2))


if __name__ == '__main__':
    main()
