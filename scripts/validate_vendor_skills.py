"""Validate pinned upstream content shipped inside the ILIA plugin."""
from pathlib import Path
import hashlib
import json
import re
from urllib.parse import unquote


def validate_vendor_skills(root: Path) -> dict:
    root = Path(root).resolve()
    lock_path = root / 'capabilities/upstream.lock.json'
    lock = json.loads(lock_path.read_text(encoding='utf-8'))
    report_path = root / 'capabilities/vendor-link-exceptions.json'
    exceptions = json.loads(report_path.read_text(encoding='utf-8')) if report_path.exists() else []
    allowed = {(e['skill'], e['file'].replace('\\', '/'), e['link']) for e in exceptions}
    names, managed, optional = set(), set(), []
    count = 0

    def check(rel, expected):
        nonlocal count
        path = (root / rel).resolve()
        if not path.is_relative_to(root) or not path.is_file():
            raise ValueError(f'Missing or escaping upstream file: {rel}')
        if hashlib.sha256(path.read_bytes()).hexdigest() != expected:
            raise ValueError(f'Upstream content changed: {rel}')
        managed.add(path)
        count += 1

    for entry in lock.get('dependencies', []):
        name = entry['id']
        folder = root / entry['package_path']
        text = (folder / 'SKILL.md').read_text(encoding='utf-8')
        match = re.search(r'^name:\s*["\']?([^\n"\']+)', text, re.M)
        if not text.startswith('---\n') or not match or match[1].strip() != name or name in names:
            raise ValueError(f'Invalid upstream skill metadata: {name}')
        names.add(name)
        for rel, expected in entry['files'].items():
            check(Path(entry['package_path']) / rel, expected)
        managed.update(p.resolve() for p in (folder / 'upstream-attribution').rglob('*') if p.is_file())
        for md in folder.rglob('*.md'):
            for line in md.read_text(encoding='utf-8').splitlines():
                if 'e.g., `[security.md](security.md)`' in line:
                    continue
                for link in re.findall(r'\]\(([^)]+)\)', line):
                    rel = unquote(link.split('#')[0].split('?')[0])
                    if not rel or '://' in rel or rel.startswith(('mailto:', '<')):
                        continue
                    target = (md.parent / rel).resolve()
                    if target.is_relative_to(root) and target.exists():
                        continue
                    key = (name, md.relative_to(folder).as_posix(), link)
                    if key in allowed:
                        optional.append(key)
                    else:
                        raise ValueError(f'Broken upstream reference: {md}: {link}')
    for entry in lock.get('shared_dependencies', []):
        for rel, expected in entry['files'].items():
            check(Path(entry['package_path']) / rel, expected)
    for entry in lock.get('supporting_reference_files', []):
        check(Path(entry['package_path']), entry['sha256'])
    return dict(names=names, managed_files=managed, upstream_files_verified=count,
                optional_related_skill_links=len(optional))
