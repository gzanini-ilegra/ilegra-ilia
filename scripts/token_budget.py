"""Estimate the static context cost of the ILIA package. A rough guide, not a replacement for /usage and /context."""
import argparse
import json
import re
import sys
from pathlib import Path

CHARS_PER_TOKEN = 4  # rule of thumb; real tokenization varies
LISTING_CAP = 1536   # Claude Code truncates the skill listing text at this many characters


def parse_frontmatter(text):
    """Top-level keys of a SKILL.md header; indented lines continue the previous key (block scalars, nested maps)."""
    lines = text.splitlines()
    if not lines or lines[0].strip() != '---':
        return {}
    fields, key = {}, None
    for line in lines[1:]:
        if line.strip() == '---':
            break
        match = re.match(r'^([A-Za-z_][\w-]*):\s*(.*)$', line)
        if match and not line.startswith((' ', '\t')):
            key = match[1]
            fields[key] = match[2].strip()
        elif key and line.startswith((' ', '\t')):
            fields[key] += ' ' + line.strip()
    return fields


def clean_scalar(value):
    value = value.strip()
    if value and value[0] in '>|':
        value = value.lstrip('>|+- ').strip()
    if value[:1] == '"':
        try:
            return json.loads(value)
        except ValueError:
            return value.strip('"')
    return value.strip("'")


def tokens(chars):
    return round(chars / CHARS_PER_TOKEN)


def read(path):
    try:
        return Path(path).read_text(encoding='utf-8-sig')
    except OSError:
        return ''


def optional_skills(root):
    path = Path(root) / 'capabilities/optional-plugins.json'
    if not path.is_file():
        return {}
    return {s: p['name'] for p in json.loads(read(path)).get('plugins', []) for s in p['skills']}


def skill_catalog(root):
    root = Path(root)
    optional = optional_skills(root)
    index = root / 'skills/index.json'
    categories = {}
    if index.is_file():
        categories = {e['name']: e.get('category', 'pacote') for e in json.loads(read(index))['skills']}
    rows = []
    for path in sorted((root / 'skills').rglob('SKILL.md')):
        text = read(path)
        fields = parse_frontmatter(text)
        if 'name' not in fields or 'description' not in fields:
            continue
        name = fields['name'].strip('"\'')
        description = clean_scalar(fields['description'])
        rows.append({'name': name, 'category': categories.get(name, 'pacote'), 'plugin': optional.get(name, 'ilia'),
                     'listing_chars': len(name) + min(len(description), LISTING_CAP),
                     'body_tokens': tokens(len(text))})
    return rows


def subagents(root):
    root = Path(root)
    found = []
    for path in sorted((root / '.codex/agents').glob('*.toml')):
        match = re.search(r'^description = "(.*)"$', read(path), re.M)
        found.append({'name': path.stem, 'listing_chars': len(match[1]) if match else 0,
                      'instruction_tokens': tokens(len(read(path)))})
    if not found:
        for path in sorted((root / 'agents').glob('*.md')):
            text = read(path)
            match = re.search(r'^description: (.*)$', text, re.M)
            found.append({'name': path.stem, 'listing_chars': len(match[1]) if match else 0,
                          'instruction_tokens': tokens(len(text))})
    return found


def report(root):
    root = Path(root).resolve()
    every = skill_catalog(root)
    skills = [r for r in every if r['plugin'] == 'ilia']
    extras = {}
    for row in every:
        if row['plugin'] != 'ilia':
            entry = extras.setdefault(row['plugin'], {'skills': 0, 'tokens': 0})
            entry['skills'] += 1
            entry['tokens'] += tokens(row['listing_chars'])
    by_category = {}
    for row in skills:
        entry = by_category.setdefault(row['category'], {'skills': 0, 'listing_chars': 0})
        entry['skills'] += 1
        entry['listing_chars'] += row['listing_chars']
    for entry in by_category.values():
        entry['tokens'] = tokens(entry.pop('listing_chars'))
    agents = subagents(root)
    return {
        'always_on_in_project_folder': {name: tokens(len(read(root / name)))
                                        for name in ('AGENTS.md', 'CLAUDE.md')},
        'skill_catalog': {'skills': len(skills), 'tokens': tokens(sum(r['listing_chars'] for r in skills)),
                          'by_category': by_category},
        'optional_plugins': extras,
        'subagent_listing': {'agents': len(agents), 'tokens': tokens(sum(a['listing_chars'] for a in agents))},
        'loaded_when_used': {
            'largest_skills': [{'name': r['name'], 'tokens': r['body_tokens']}
                               for r in sorted(every, key=lambda r: -r['body_tokens'])[:8]],
            'subagent_instructions_each': {a['name']: a['instruction_tokens'] for a in agents}},
        'note': f'Estimativa de ~{CHARS_PER_TOKEN} caracteres por token. Use /usage e /context no Claude Code para os valores reais.'}


def render(data):
    lines = ['Custo fixo estimado de contexto (tokens aproximados)', '']
    always = data['always_on_in_project_folder']
    lines.append(f"Sempre carregado na pasta do projeto: AGENTS.md ~{always['AGENTS.md']}, CLAUDE.md ~{always['CLAUDE.md']}")
    catalog = data['skill_catalog']
    lines.append(f"Catalogo de {catalog['skills']} habilidades (em toda conversa com o plugin ativo): ~{catalog['tokens']}")
    for category, entry in sorted(catalog['by_category'].items(), key=lambda kv: -kv[1]['tokens']):
        lines.append(f"  {category:24} {entry['skills']:3} habilidades ~{entry['tokens']}")
    for name, entry in data.get('optional_plugins', {}).items():
        lines.append(f"Plugin opcional {name}: {entry['skills']} habilidades ~{entry['tokens']} (so se instalado)")
    listing = data['subagent_listing']
    lines.append(f"Descricao dos {listing['agents']} subagentes: ~{listing['tokens']}")
    lines += ['', 'Carregado so quando a habilidade e usada (maiores):']
    lines += [f"  {row['name']:34} ~{row['tokens']}" for row in data['loaded_when_used']['largest_skills']]
    lines += ['', data['note']]
    return '\n'.join(lines)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--json', action='store_true', help='Print the report as JSON')
    parser.add_argument('--root', default=str(Path(__file__).resolve().parents[1]), help='Package folder to measure')
    args = parser.parse_args(argv)
    data = report(args.root)
    sys.stdout.write((json.dumps(data, ensure_ascii=False, indent=2) if args.json else render(data)) + '\n')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
