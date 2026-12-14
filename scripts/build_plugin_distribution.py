"""Build the portable plugin from organized source skills without changing upstream files."""
from pathlib import Path
import json
import os
import re
import shutil
import tomllib
from urllib.parse import unquote
from secret_guard import require_clean, forbidden_path


AGENT_MODELS_FILE = '.claude-plugin/agent-models.json'
MODEL_ALIASES = {'sonnet', 'opus', 'haiku', 'fable', 'inherit'}


def load_agent_models(root, roles):
    """Model per Claude Code subagent from .claude-plugin/agent-models.json; unlisted roles use the session model."""
    path = Path(root) / AGENT_MODELS_FILE
    if not path.is_file():
        return {}
    models = json.loads(path.read_text(encoding='utf-8')).get('models', {})
    unknown = sorted(set(models) - set(roles))
    invalid = sorted(role for role, model in models.items()
                     if model not in MODEL_ALIASES and not re.fullmatch(r'claude-[a-z0-9.-]+', str(model)))
    if unknown or invalid:
        raise ValueError(f'Invalid {AGENT_MODELS_FILE}: unknown roles {unknown}, invalid models {invalid}')
    return models


def build_claude_agents(root, dest):
    """Generate Claude Code subagents from the Codex role files, the single source of the six roles."""
    out = dest / 'agents'
    roles = {}
    for toml in sorted((root / '.codex/agents').glob('*.toml')):
        data = tomllib.loads(toml.read_text(encoding='utf-8'))
        roles[data['name'].replace('_', '-')] = data
    models = load_agent_models(root, roles)
    for name, data in roles.items():
        out.mkdir(exist_ok=True)
        model_line = f'model: {models[name]}\n' if name in models else ''
        (out / (name + '.md')).write_text(
            '---\nname: ' + name + '\ndescription: ' + json.dumps(data['description'], ensure_ascii=False) + '\n'
            + model_line + '---\n\n' + data['developer_instructions'].strip() + '\n', encoding='utf-8')


OPTIONAL_FILE = 'capabilities/optional-plugins.json'


def optional_plugins(root):
    """Plugins opcionais declarados na fonte: {nome: {description, skills}}."""
    path = Path(root) / OPTIONAL_FILE
    if not path.is_file():
        return {}
    return {p['name']: p for p in json.loads(path.read_text(encoding='utf-8')).get('plugins', [])}


def _replace_marked(target, root):
    if target.exists():
        marker = target / '.ilia/build.json'
        if not marker.is_file() or json.loads(marker.read_text(encoding='utf-8')).get('source_root') != str(root):
            raise ValueError('Refusing to replace a directory not created by this builder: ' + str(target))
        shutil.rmtree(target)
    target.mkdir(parents=True)


def split_optional(root, dest, version):
    """Move as habilidades dos plugins opcionais de dist/ilia para dist/<plugin>, sem alterar os arquivos."""
    from validate_vendor_skills import validate_vendor_skills
    plugins = optional_plugins(root)
    lock_path = dest / 'capabilities/upstream.lock.json'
    lock = json.loads(lock_path.read_text(encoding='utf-8'))
    marker_path = dest / '.ilia/project.json'
    marker = json.loads(marker_path.read_text(encoding='utf-8'))
    marker['source_workspace'] = str(root)
    marker_path.write_text(json.dumps(marker, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    catalog_path = dest / 'capabilities/catalog.json'
    catalog = json.loads(catalog_path.read_text(encoding='utf-8'))
    moved, report = {}, {}
    for name, spec in plugins.items():
        if not re.fullmatch(r'ilia-[a-z0-9-]+', name):
            raise ValueError('Invalid optional plugin name: ' + name)
        target = (Path(root) / 'dist' / name).resolve()
        if not target.is_relative_to(Path(root) / 'dist'):
            raise ValueError('Optional plugin target escapes dist')
        _replace_marked(target, root)
        deps = []
        for skill in spec['skills']:
            src = dest / 'skills' / skill
            if not (src / 'SKILL.md').is_file():
                raise ValueError(f'Optional plugin {name} lists a missing skill: {skill}')
            (target / 'skills').mkdir(exist_ok=True)
            shutil.move(str(src), str(target / 'skills' / skill))
            moved[skill] = name
            deps += [e for e in lock['dependencies'] if e['id'] == skill]
        (target / 'capabilities').mkdir()
        (target / 'capabilities/upstream.lock.json').write_text(json.dumps(
            {'schema_version': lock['schema_version'], 'dependencies': deps, 'supporting_reference_files': [],
             'shared_dependencies': []}, indent=2) + '\n', encoding='utf-8')
        manifest = {'name': name, 'version': version, 'description': spec['description'],
                    'author': {'name': 'Projeto ILIA'}, 'skills': './skills/'}
        for rel in ('plugin.json', '.claude-plugin/plugin.json', '.codex-plugin/plugin.json'):
            (target / rel).parent.mkdir(parents=True, exist_ok=True)
            (target / rel).write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
        (target / 'README.md').write_text(
            f'# {name}\n\n{spec["description"]}\n\nPlugin opcional do ILIA, gerado pelo build a partir de '
            '`skills/generalistas`. Conteúdo oficial sem alterações; licenças em `skills/*/upstream-attribution`.\n',
            encoding='utf-8')
        (target / '.ilia').mkdir()
        (target / '.ilia/build.json').write_text(json.dumps(dict(source_root=str(root), skills=spec['skills'],
            format='optional_plugin'), indent=2) + '\n', encoding='utf-8')
        scan = require_clean(target)
        vendor = validate_vendor_skills(target)
        report[name] = {'skills': sorted(vendor['names']), 'upstream_files_verified': vendor['upstream_files_verified'],
                        'security_scan': scan}
    if not moved:
        return report
    lock['dependencies'] = [e for e in lock['dependencies'] if e['id'] not in moved]
    lock_path.write_text(json.dumps(lock, indent=2) + '\n', encoding='utf-8')
    for e in catalog['capabilities']:
        if e['id'] in moved:
            e['plugin'] = moved[e['id']]
            e['local_entrypoint'] = f"{moved[e['id']]}:skills/{e['id']}/SKILL.md"
    catalog_path.write_text(json.dumps(catalog, indent=2) + '\n', encoding='utf-8')
    # Links de documentos do plugin principal para habilidades que mudaram de plugin viram texto.
    gone = {(dest / 'skills' / skill).resolve(): plugin for skill, plugin in moved.items()}

    def unlink(md):
        def repl(m):
            target = (md.parent / unquote(m[2].split('#')[0])).resolve()
            hit = next((plugin for folder, plugin in gone.items() if target == folder or target.is_relative_to(folder)), None)
            return f'{m[1]} (plugin opcional {hit})' if hit else m[0]
        return repl

    for md in dest.rglob('*.md'):
        text = md.read_text(encoding='utf-8')
        new = re.sub(r'\[([^\]]+)\]\(([^)#:]+(?:#[^)]*)?)\)', unlink(md), text)
        if new != text:
            md.write_text(new, encoding='utf-8')
    for rel in ('.claude-plugin/marketplace.json', '.agents/plugins/marketplace.json'):
        market = dest / rel
        if market.is_file():
            data = json.loads(market.read_text(encoding='utf-8'))
            data['plugins'] = data['plugins'][:1]
            market.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    return report


def build(root):
    root = Path(root).resolve()
    require_clean(root)
    dest = (root / 'dist/ilia').resolve()
    if not dest.is_relative_to(root / 'dist'):
        raise ValueError('Distribution target escapes the source dist directory')
    if dest.exists():
        marker = dest / '.ilia/build.json'
        if not marker.is_file() or json.loads(marker.read_text(encoding='utf-8')).get('source_root') != str(root):
            raise ValueError('Refusing to replace a directory not created by this builder')
        shutil.rmtree(dest)
    dest.mkdir(parents=True)
    skill_map = {p.parent.relative_to(root).as_posix(): 'skills/' + p.parent.name
                 for p in (root / 'skills').rglob('SKILL.md')}
    if len(set(skill_map.values())) != len(skill_map):
        raise ValueError('Duplicate skill names across source groups')
    mapping = dict(skill_map)
    for folder in (root / 'skills/generalistas').iterdir():
        if folder.is_dir() and not (folder / 'SKILL.md').exists():
            mapping[folder.relative_to(root).as_posix()] = 'skills/' + folder.name

    def mapped(rel):
        rel = Path(rel).as_posix()
        for old in sorted(mapping, key=len, reverse=True):
            if rel == old or rel.startswith(old + '/'):
                return mapping[old] + rel[len(old):]
        return rel

    vendor = json.loads((root / 'capabilities/upstream.lock.json').read_text(encoding='utf-8'))
    vendor_dirs = {e['package_path'] for e in vendor['dependencies']}
    protected = vendor_dirs | {'skills/generalistas/databricks-lakebase', 'skills/generalistas/databricks-pipelines'}
    for path in root.rglob('*'):
        rel = path.relative_to(root)
        if any(part in ('.git', '__pycache__', 'dist', '.venv') for part in rel.parts) or not path.is_file():
            continue
        if rel.parts[:2] == ('.agents', 'skills'):
            continue
        if rel.parts[:2] == ('.claude', 'worktrees'):  # checkouts locais de outras tarefas, não fazem parte do pacote
            continue
        if forbidden_path(rel):
            raise ValueError('Credential file cannot be packaged: ' + rel.as_posix())
        target = dest / mapped(rel)
        # The source index describes the grouped source; it is not a skill in the distribution.
        if rel.as_posix() in {'skills/README.md', 'docs/research/plugin-installation.json'}:
            continue
        target.parent.mkdir(parents=True, exist_ok=True)
        upstream = any(rel.as_posix() == p or rel.as_posix().startswith(p + '/') for p in protected)
        if path.suffix != '.md' or upstream:
            shutil.copy2(path, target)
            continue
        text = path.read_text(encoding='utf-8')
        def link_replace(match):
            link = match[1]
            if link.startswith(('http:', 'https:', '#', 'mailto:')):
                return match[0]
            clean, sep, fragment = link.partition('#')
            original = (path.parent / unquote(clean)).resolve()
            if not original.is_relative_to(root):
                return match[0]
            destination = dest / mapped(original.relative_to(root))
            new = Path(os.path.relpath(destination, target.parent)).as_posix()
            return '](' + new + (sep + fragment if sep else '') + ')'
        text = re.sub(r'\]\(([^)]+)\)', link_replace, text)
        for old in sorted(mapping, key=len, reverse=True):
            text = text.replace(old + '/', mapping[old] + '/')
        target.write_text(text, encoding='utf-8')
    marker_path = dest / '.ilia/project.json'
    marker = json.loads(marker_path.read_text(encoding='utf-8'))
    marker['source_workspace'] = str(root)
    marker_path.write_text(json.dumps(marker, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    catalog_path = dest / 'capabilities/catalog.json'
    catalog = json.loads(catalog_path.read_text(encoding='utf-8'))
    for e in catalog['capabilities']:
        e['source_entrypoint'] = e['local_entrypoint']
        e['local_entrypoint'] = mapped(e['local_entrypoint'])
        e['license_ref'] = [mapped(p) for p in e['license_ref']]
        e['shared_dependencies'] = [mapped(p) for p in e['shared_dependencies']]
    catalog_path.write_text(json.dumps(catalog, indent=2) + '\n', encoding='utf-8')
    for e in vendor['dependencies']:
        e['package_path'] = mapped(e['package_path'])
    for e in vendor['shared_dependencies']:
        e['package_path'] = mapped(e['package_path'])
    for e in vendor['supporting_reference_files']:
        e['package_path'] = mapped(e['package_path'])
    (dest / 'capabilities/upstream.lock.json').write_text(json.dumps(vendor, indent=2) + '\n', encoding='utf-8')
    market = dest / '.agents/plugins/marketplace.json'
    data = json.loads(market.read_text(encoding='utf-8'))
    data['plugins'][0]['source']['path'] = './'
    market.write_text(json.dumps(data, indent=2) + '\n', encoding='utf-8')
    claude_market = dest / '.claude-plugin/marketplace.json'
    if claude_market.is_file():
        data = json.loads(claude_market.read_text(encoding='utf-8'))
        data['plugins'][0]['source'] = './'
        claude_market.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    build_claude_agents(root, dest)
    version = json.loads((root / 'plugin.json').read_text(encoding='utf-8'))['version']
    extras = split_optional(root, dest, version)
    optional_skills = {s for spec in optional_plugins(root).values() for s in spec['skills']}
    (dest / '.ilia/build.json').write_text(json.dumps(dict(source_root=str(root),
        skill_mapping=skill_map, format='flat_portable_plugin'), indent=2) + '\n', encoding='utf-8')
    from validate_plugin import validate
    require_clean(dest)
    validation = validate(dest)
    if set(validation['skills']) != {Path(old).name for old in skill_map} - optional_skills:
        raise ValueError('Distribution lost skills')
    validation['optional_plugins'] = extras
    return dest, validation


if __name__ == '__main__':
    dest, validation = build(Path(__file__).resolve().parents[1])
    print(json.dumps(dict(distribution=str(dest), validation=validation), indent=2))
