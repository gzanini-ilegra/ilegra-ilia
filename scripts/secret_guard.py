"""Heuristic source/build guard. Findings contain location and rule, never a value."""
from pathlib import Path
import re

SENSITIVE_NAMES = {'.databrickscfg', 'credentials', 'id_rsa', 'id_ed25519'}
SENSITIVE_DIRS = {'.azure', '.aws', '.ssh'}
ASSIGNMENT = re.compile(r'''(?i)\b(?:client[_-]?secret|secret[_-]?value|password|access[_-]?token|refresh[_-]?token|authorization)\b["']?\s*[:=]\s*["']([^"'\r\n]{20,})["']''')
PLACEHOLDERS = ('synthetic-', 'example-', 'fake-', '<', '[redacted]', '${')


def inspect_text(text):
    findings = []
    for number, line in enumerate(text.splitlines(), 1):
        if re.search(r'-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----', line):
            findings.append({'line': number, 'rule': 'private_key'})
        for match in ASSIGNMENT.finditer(line):
            value = match[1].strip()
            if not value.lower().startswith(PLACEHOLDERS):
                findings.append({'line': number, 'rule': 'credential_literal'})
    return findings


def forbidden_path(path):
    path = Path(path)
    return (any(p.lower() in SENSITIVE_DIRS for p in path.parts)
        or path.name.lower() in SENSITIVE_NAMES
        or (path.name.lower().startswith('.env') and path.name.lower() != '.env.example')
        or path.suffix.lower() in {'.pfx', '.p12', '.key'})


def inspect_tree(root):
    root = Path(root).resolve()
    findings = []
    for path in root.rglob('*'):
        rel = path.relative_to(root)
        if any(p in ('.git', 'dist', '__pycache__', '.venv') for p in rel.parts) or not path.is_file():
            continue
        if forbidden_path(rel):
            findings.append({'path': rel.as_posix(), 'rule': 'credential_file'})
            continue
        if path.suffix.lower() not in {'.md', '.txt', '.json', '.yaml', '.yml', '.toml', '.py', '.ps1', '.sql'}:
            continue
        try:
            text = path.read_text(encoding='utf-8-sig')
        except UnicodeError:
            continue
        for finding in inspect_text(text):
            findings.append({'path': rel.as_posix(), **finding})
    return findings


def require_clean(root):
    findings = inspect_tree(root)
    if findings:
        import json
        raise ValueError('Potential credential material; build blocked. Locations only: ' + json.dumps(findings))
    return {'status': 'passed', 'scope': 'heuristic text and sensitive-file scan; not a DLP guarantee'}


if __name__ == '__main__':
    import json
    print(json.dumps(require_clean(Path(__file__).resolve().parents[1]), indent=2))
