"""Keep the installed ILIA plugin in sync with this maintained source.

Meant to run on a schedule (see install_auto_refresh.ps1). Each run is short: it looks for edits to the
source files, waits until they have settled, then regenerates the central documentation and refreshes the
Claude Code and/or Codex installation. State and log live outside the project, so they never change the
documentation signature.
"""
import argparse
import datetime as dt
import hashlib
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent
ROOT = SCRIPTS.parent
sys.path.insert(0, str(SCRIPTS))
from update_documentation import snapshot  # noqa: E402

# Mirrors update_documentation.snapshot: these are not part of the documentation signature.
EXCLUDED_PARTS = {'.git', 'dist', '__pycache__', '.venv', 'history'}
GENERATED_FILES = {'DOCUMENTACAO.md', 'docs/documentation-state.json', 'docs/research/plugin-installation.json'}
# install_ilia.py rewrites this marker on every run; that must not count as a new edit.
SELF_WRITTEN = {'.ilia/project.json'}


def is_source(root):
    return (Path(root) / 'skills/generalistas').is_dir()


def _walk(root):
    root = Path(root)
    files, folders = [], []
    for folder, dirs, names in os.walk(root):
        here = Path(folder).relative_to(root).parts
        # Linked worktrees under .claude/worktrees are other checkouts, not this package.
        dirs[:] = [d for d in dirs if d not in EXCLUDED_PARTS and here + (d,) != ('.claude', 'worktrees')]
        for d in dirs:
            folders.append((Path(folder) / d).relative_to(root).as_posix())
        for name in names:
            rel = (Path(folder) / name).relative_to(root).as_posix()
            if rel in GENERATED_FILES or (rel.startswith('capabilities/') and 'verification' in name):
                continue
            files.append(rel)
    return sorted(files), sorted(folders)


def tracked_files(root):
    """Files covered by the documentation signature."""
    return _walk(root)[0]


def stat_signature(root):
    """Cheap fingerprint (names, sizes, mtimes) plus the newest edit time in nanoseconds."""
    files, folders = _walk(root)
    entries = ['directory:' + d for d in folders]
    newest = 0
    for rel in files:
        try:
            info = (Path(root) / rel).stat()
        except OSError:
            continue
        entries.append(f'{rel}|{info.st_size}|{info.st_mtime_ns}')
        if rel not in SELF_WRITTEN:  # the refresh rewrites its own marker; only real edits should delay it
            newest = max(newest, info.st_mtime_ns)
    return hashlib.sha256('\n'.join(entries).encode('utf-8')).hexdigest(), newest


def content_state(root):
    snap = snapshot(Path(root).resolve())
    return hashlib.sha256(json.dumps(snap, sort_keys=True).encode('utf-8')).hexdigest(), snap


def state_dir():
    override = os.environ.get('ILIA_AUTO_REFRESH_HOME')
    if override:
        base = Path(override)
    elif os.environ.get('LOCALAPPDATA'):
        base = Path(os.environ['LOCALAPPDATA']) / 'ILIA' / 'auto-refresh'
    else:
        base = Path.home() / '.ilia-auto-refresh'
    base.mkdir(parents=True, exist_ok=True)
    return base


def load_state(path, root):
    try:
        state = json.loads(Path(path).read_text(encoding='utf-8'))
    except (OSError, ValueError):
        return {}
    return state if state.get('root') == str(root) else {}


def save_state(path, state):
    path = Path(path)
    temp = path.with_suffix('.tmp')
    temp.write_text(json.dumps(state, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    temp.replace(path)


class Log:
    def __init__(self, path):
        self.path = Path(path)

    def write(self, message):
        line = f"{dt.datetime.now().astimezone().isoformat(timespec='seconds')} {message}"
        if self.path.exists() and self.path.stat().st_size > 512 * 1024:
            self.path.replace(self.path.with_suffix('.log.1'))
        with open(self.path, 'a', encoding='utf-8') as handle:
            handle.write(line + '\n')
        say(line)


def say(message):
    if sys.stdout:
        print(message)


class FileLock:
    """Process-wide lock released by the OS if the process dies."""

    def __init__(self, path):
        self.path = Path(path)
        self.handle = None

    def acquire(self):
        handle = open(self.path, 'a+b')
        try:
            handle.seek(0, 2)
            if handle.tell() == 0:
                handle.write(b'0')
                handle.flush()
            handle.seek(0)
            if os.name == 'nt':
                import msvcrt
                msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl
                fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError:
            handle.close()
            return False
        self.handle = handle
        return True

    def release(self):
        if not self.handle:
            return
        try:
            if os.name == 'nt':
                import msvcrt
                self.handle.seek(0)
                msvcrt.locking(self.handle.fileno(), msvcrt.LK_UNLCK, 1)
            else:
                import fcntl
                fcntl.flock(self.handle, fcntl.LOCK_UN)
        finally:
            self.handle.close()
            self.handle = None


def python_exe():
    exe = Path(sys.executable)
    if exe.name.lower() == 'pythonw.exe' and exe.with_name('python.exe').is_file():
        return str(exe.with_name('python.exe'))
    return str(exe)


def run_command(command, root, timeout):
    result = subprocess.run(command, cwd=root, capture_output=True, text=True, encoding='utf-8', errors='replace',
                            timeout=timeout, stdin=subprocess.DEVNULL,
                            creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))
    return result.returncode, ((result.stdout or '') + (result.stderr or '')).strip()


def pick_host(choice):
    if choice != 'auto':
        return choice
    available = [name for name in ('codex', 'claude') if shutil.which(name)]
    if not available:
        raise RuntimeError('Nem codex nem claude foram encontrados no PATH; use --host ou ajuste o PATH.')
    return 'all' if len(available) == 2 else available[0]


def pipeline(root, host, log, runner=run_command):
    """Regenerate the documentation, then validate, test, build and refresh the installation."""
    root = Path(root)
    python = python_exe()
    steps = [('documentacao', [python, str(root / 'scripts/update_documentation.py'), '--write'], 180),
             ('instalacao', [python, str(root / 'scripts/install_ilia.py'), '--refresh', '--host', host], 900)]
    for name, command, timeout in steps:
        log.write(f'etapa {name}: iniciando')
        code, output = runner(command, root, timeout)
        if code:
            raise RuntimeError(f'etapa {name} falhou (codigo {code}): ' + output[-1200:])
        log.write(f'etapa {name}: concluida')


def sync(root, folder, log, *, force=False, dry_run=False, quiet_seconds=60, host='auto', pipeline_fn=None):
    """Decide whether a refresh is due and run it. Returns {'action': ..., ...}."""
    root = Path(root).resolve()
    pipeline_fn = pipeline_fn or pipeline
    state_file = Path(folder) / 'state.json'
    state = load_state(state_file, root)
    state['root'] = str(root)
    signature, newest = stat_signature(root)
    if state.get('checked_signature') == signature and state.get('checked_hash'):
        digest = state['checked_hash']
    else:
        digest, _ = content_state(root)
    state.update(checked_signature=signature, checked_hash=digest)
    if not force:
        if state.get('synced_hash') is None:
            state.update(synced_hash=digest, last_result='baseline', synced_at=_now())
            save_state(state_file, state)
            log.write('linha de base registrada; nenhuma atualizacao necessaria agora')
            return {'action': 'baseline'}
        if digest == state['synced_hash']:
            save_state(state_file, state)
            say('ILIA instalado esta em dia com a fonte.')
            return {'action': 'up_to_date'}
        if digest == state.get('failed_hash'):
            save_state(state_file, state)
            say('A ultima tentativa falhou com estes mesmos arquivos; aguardando uma nova edicao (veja o log).')
            return {'action': 'waiting_after_failure'}
        if quiet_seconds and time.time_ns() - newest < quiet_seconds * 1_000_000_000:
            save_state(state_file, state)
            say(f'Arquivos editados ha menos de {quiet_seconds}s; aguardando a edicao terminar.')
            return {'action': 'editing'}
    if dry_run:
        say('Haveria atualizacao (modo de teste: nada foi executado).')
        return {'action': 'would_refresh'}
    pre_digest, pre_snap = content_state(root)
    error = None
    chosen = host
    try:
        chosen = pick_host(host)
        log.write(f'mudancas detectadas; atualizando documentacao e instalacao (host: {chosen})')
        pipeline_fn(root, chosen, log)
    except Exception as exc:  # any failure must be recorded, never retried in a loop
        error = exc
    post_digest, post_snap = content_state(root)
    if error is None:
        changed = {key for key in set(pre_snap) | set(post_snap) if pre_snap.get(key) != post_snap.get(key)}
        # Edits made by the user while the refresh was running are not absorbed: they trigger another run.
        synced = post_digest if changed <= SELF_WRITTEN else pre_digest
        state.update(synced_hash=synced, synced_at=_now(), last_result='synced', failed_hash=None, last_error=None,
                     host=chosen)
        result = {'action': 'synced', 'host': chosen}
        log.write('ILIA atualizado e instalado com sucesso; abra uma conversa nova para usar a versao nova')
    else:
        state.update(failed_hash=pre_digest, failed_at=_now(), last_result='failed', last_error=str(error)[:2000])
        result = {'action': 'failed', 'error': str(error)}
        log.write('FALHA na atualizacao: ' + str(error)[:1500])
    state.update(checked_signature=stat_signature(root)[0], checked_hash=post_digest)
    save_state(state_file, state)
    return result


def _now():
    return dt.datetime.now().astimezone().isoformat(timespec='seconds')


def status(root, folder):
    root = Path(root).resolve()
    state = load_state(Path(folder) / 'state.json', root)
    digest, _ = content_state(root)
    synced = state.get('synced_hash')
    return {'source': str(root), 'last_result': state.get('last_result', 'nenhuma execucao'),
            'synced_at': state.get('synced_at'), 'last_error': state.get('last_error'),
            'pending_changes': None if synced is None else digest != synced,
            'state_folder': str(folder), 'log': str(Path(folder) / 'auto-refresh.log')}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--force', action='store_true', help='Refresh now, even if nothing seems to have changed')
    parser.add_argument('--dry-run', action='store_true', help='Only report whether a refresh would run')
    parser.add_argument('--status', action='store_true', help='Show the last result and whether changes are pending')
    parser.add_argument('--quiet-seconds', type=int, default=60,
                        help='Wait until files have been untouched for this long (default: 60)')
    parser.add_argument('--host', choices=['auto', 'codex', 'claude', 'all'], default='auto',
                        help='Which installation to refresh (default: every CLI found on PATH)')
    args = parser.parse_args(argv)
    if not is_source(ROOT):
        sys.stderr.write('Execute a partir da pasta-fonte do ILIA, nao da copia em dist/ilia.\n')
        return 1
    folder = state_dir()
    log = Log(folder / 'auto-refresh.log')
    if args.status:
        say(json.dumps(status(ROOT, folder), ensure_ascii=False, indent=2))
        return 0
    lock = FileLock(folder / 'lock')
    if not lock.acquire():
        say('Ja existe uma atualizacao em andamento.')
        return 0
    try:
        result = sync(ROOT, folder, log, force=args.force, dry_run=args.dry_run,
                      quiet_seconds=args.quiet_seconds, host=args.host)
    finally:
        lock.release()
    return 1 if result['action'] == 'failed' else 0


if __name__ == '__main__':
    raise SystemExit(main())
