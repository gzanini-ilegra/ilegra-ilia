"""Resolve the maintained ILIA source without treating an installed cache as it."""
import json
from pathlib import Path


def resolve_source(package_root: Path) -> tuple[Path, Path]:
    package_root = Path(package_root).resolve()
    marker = json.loads((package_root / '.ilia/project.json').read_text(encoding='utf-8'))
    if marker.get('project') != 'ILIA':
        raise ValueError('Package marker does not identify ILIA')
    declared = Path(marker['source_workspace'])
    if declared == Path('.'):
        source = package_root
    elif declared.is_absolute():
        source = declared.resolve()
    else:
        raise ValueError('source_workspace must be absolute or refer to the checkout itself')
    parts = [p.casefold() for p in source.parts]
    if any(parts[i:i+2] == ['plugins', 'cache'] for i in range(len(parts)-1)):
        raise ValueError('The installed plugin cache cannot be the maintained source')
    for name in ['README.md', 'AGENTS.md', '.ilia/project.json']:
        if not (source / name).is_file():
            raise FileNotFoundError(f'Maintained source is unavailable: {source / name}')
    context = (source / marker['context_path']).resolve()
    if not context.is_relative_to(source):
        raise ValueError('Client context must remain inside the maintained source')
    if not (context / 'context-index.json').is_file():
        raise FileNotFoundError(f'Client context is unavailable: {context}')
    return source, context


if __name__ == '__main__':
    source, context = resolve_source(Path(__file__).resolve().parents[1])
    print(json.dumps({'source_workspace': str(source), 'context_path': str(context)}, indent=2))
