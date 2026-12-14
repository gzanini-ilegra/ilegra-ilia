"""Validate this local package, links, skill entry points and original-source hashes."""
from pathlib import Path
import hashlib
import json
import re
import sys
import tomllib
from urllib.parse import unquote

from update_documentation import check as check_documentation
from secret_guard import require_clean
from context_source import resolve_source
from validate_vendor_skills import validate_vendor_skills


def _outside_package(root: Path, path: Path) -> bool:
    """Git metadata, the generated dist and linked worktrees under .claude/worktrees are not package files."""
    parts = path.relative_to(root).parts
    return '.git' in parts or 'dist' in parts or parts[:2] == ('.claude', 'worktrees')


def validate(root: Path) -> dict:
    root = Path(root).resolve()
    documentation = check_documentation(root)
    security_scan = require_clean(root)
    portable = json.loads((root / 'plugin.json').read_text(encoding='utf-8'))
    compat = json.loads((root / '.codex-plugin/plugin.json').read_text(encoding='utf-8'))
    if portable['name'] != 'ilia' or portable['name'] != compat['name']:
        raise ValueError('Plugin identity mismatch')
    if portable['version'] != compat['version']:
        raise ValueError('Plugin versions differ')
    marketplace = json.loads((root / '.agents/plugins/marketplace.json').read_text(encoding='utf-8'))
    if marketplace['name'] != 'ilia-local' or marketplace['plugins'][0]['source'] != {'source': 'local', 'path': './dist/ilia' if (root / 'skills/generalistas').is_dir() else './'}:
        raise ValueError('Unexpected marketplace target')
    claude = json.loads((root / '.claude-plugin/plugin.json').read_text(encoding='utf-8'))
    if claude['name'] != portable['name'] or claude['version'] != portable['version']:
        raise ValueError('Claude Code manifest differs from the plugin identity or version')
    claude_market = json.loads((root / '.claude-plugin/marketplace.json').read_text(encoding='utf-8'))
    expected_source = './dist/ilia' if (root / 'skills/generalistas').is_dir() else './'
    entry = claude_market['plugins'][0]
    if claude_market['name'] != 'ilia-local' or entry['name'] != 'ilia' or entry['source'] != expected_source or entry['version'] != portable['version']:
        raise ValueError('Unexpected Claude Code marketplace target')
    if expected_source == './':
        roles = {p.stem.replace('_', '-') for p in (root / '.codex/agents').glob('*.toml')}
        if roles != {p.stem for p in (root / 'agents').glob('*.md')}:
            raise ValueError('Claude Code subagents do not match the Codex role files')
    if (root / '.claude-plugin/agent-models.json').is_file():
        from build_plugin_distribution import load_agent_models
        role_names = ({p.stem.replace('_', '-') for p in (root / '.codex/agents').glob('*.toml')}
                      or {p.stem for p in (root / 'agents').glob('*.md')})
        load_agent_models(root, role_names)
    skills = sorted((root / 'skills').rglob('SKILL.md'))
    if not skills:
        raise ValueError('Package contains no skills')
    vendor = validate_vendor_skills(root)
    names = set(vendor['names'])
    for path in skills:
        if path.parent.name in vendor['names']:
            continue
        text = path.read_text(encoding='utf-8')
        match = re.match(r'^---\nname: ([a-z0-9-]+)\ndescription: (.+)\n---\n', text)
        if not match or match[1] != path.parent.name:
            raise ValueError(f'Invalid frontmatter or directory name: {path}')
        description = json.loads(match[2])
        if not description or len(description) > 1024 or match[1] in names:
            raise ValueError(f'Invalid/duplicate skill metadata: {path}')
        names.add(match[1])
        if not (path.parent / 'agents/openai.yaml').is_file():
            raise ValueError(f'Skill UI metadata is missing: {path}')
    for path in root.rglob('*.md'):
        if _outside_package(root, path) or path.resolve() in vendor['managed_files']:
            continue
        text = path.read_text(encoding='utf-8')
        if text.count('```') % 2:
            raise ValueError(f'Unbalanced code fences: {path}')
        for link in re.findall(r'\]\(([^)]+)\)', text):
            if link.startswith(('http://', 'https://', '#')):
                continue
            target = (path.parent / unquote(link.split('#')[0])).resolve()
            if not target.is_relative_to(root) or not target.exists():
                raise ValueError(f'Broken or escaping package link: {path}: {link}')
    for path in root.rglob('*.json'):
        if not _outside_package(root, path):
            json.loads(path.read_text(encoding='utf-8-sig'))
    for path in root.rglob('*.toml'):
        if not _outside_package(root, path):
            tomllib.loads(path.read_text(encoding='utf-8'))
    manifest = json.loads((root / 'clients/tke/sources/manifest.json').read_text(encoding='utf-8'))
    for entry in manifest['files']:
        file = root / 'clients/tke/sources' / entry['file']
        if hashlib.sha256(file.read_bytes()).hexdigest() != entry['sha256']:
            raise ValueError(f'Original source was changed: {file}')
    source, context = resolve_source(root)
    return {'plugin': portable['name'], 'version': portable['version'],
            'documentation': documentation, 'security_scan': security_scan, 'skills': sorted(names), 'upstream_files_verified': vendor['upstream_files_verified'],
            'optional_related_skill_links': vendor['optional_related_skill_links'], 'original_sources_verified': len(manifest['files']),
            'source_workspace': str(source), 'context_path': str(context), 'status': 'valid'}


if __name__ == '__main__':
    try:
        print(json.dumps(validate(Path(__file__).resolve().parents[1]), ensure_ascii=True, indent=2))
    except Exception as error:
        print(f'Validation failed: {error}', file=sys.stderr)
        raise SystemExit(1)
