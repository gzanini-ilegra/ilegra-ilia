"""Partes comuns dos hooks do ILIA (Claude Code e Codex).

* deferred_to_project: o hook do plugin cede ao hook de projeto quando roda dentro da pasta-fonte.
* loaded_skills: habilidades carregadas na conversa, lidas do transcript. O transcript só cresce, então a leitura é
  incremental: um cache local guarda até onde já foi lido e o que foi encontrado; se o arquivo encolher ou trocar de
  início, a leitura recomeça do zero. O cache só acelera; sem ele (erro de disco, pasta temporária indisponível) o
  transcript é lido inteiro, como antes.
* command_of / plain_search / respond / run: extração do comando, reconhecimento de busca pura, saída e falha aberta.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import sys
import tempfile
from pathlib import Path

CODEX_READ = re.compile(r"skills[\\/]+(?:[^\\/\"']+[\\/]+)*?([a-z0-9-]+)[\\/]+SKILL\.md")
SKILL_TEXT = re.compile(r"(?:Launching skill:\s*|Base directory for this skill:[^\n\"]*?[\\/]skills[\\/](?:[^\\/\"\n]+[\\/])*)"
                        r"([A-Za-z0-9:_-]+)")
CACHE_DIR = Path(tempfile.gettempdir()) / "ilia-hooks"
HEAD_BYTES = 512

# Busca ou registro de texto que não executa o que cita: grep/rg/findstr/Select-String, git grep/log/commit.
# Só vale para um segmento sem pipe, substituição de comando, redirecionamento de entrada nem pré-processador (rg --pre).
PLAIN_SEARCH = re.compile(r"^\s*(?:grep|egrep|fgrep|rg|findstr|Select-String|sls|git\s+(?:-C\s+\S+\s+)?(?:grep|log|commit))\b", re.I)
UNSAFE_IN_SEARCH = re.compile(r"\||\$\(|`|<\(|<<|--pre\b")


def deferred_to_project(script: str) -> bool:
    """Chamado pelo plugin (--plugin) dentro da pasta-fonte do ILIA: o hook de projeto já cobre, não repetir.
    Claude Code informa a pasta em CLAUDE_PROJECT_DIR; o Codex roda o hook na pasta da sessão."""
    if "--plugin" not in sys.argv:
        return False
    project = Path(os.environ.get("CLAUDE_PROJECT_DIR") or Path.cwd())
    return (project / "scripts/hooks" / script).is_file()


def _scan(text: str, found: set[str]) -> None:
    for line in text.splitlines():
        if "kill" not in line and "KILL" not in line:  # a maioria das linhas não fala de habilidade
            continue
        # Codex: a habilidade entra quando o modelo lê o SKILL.md por uma ferramenta (Get-Content, cat...).
        # Só conta em linha de chamada de ferramenta: a lista inicial do Codex cita o caminho de todas.
        if "SKILL.md" in line and ('"custom_tool_call"' in line or '"function_call"' in line):
            found.update(CODEX_READ.findall(line))
        if '"Skill"' in line:
            try:
                entry = json.loads(line)
            except ValueError:
                entry = {}
            message = entry.get("message") if isinstance(entry, dict) else None
            content = message.get("content") if isinstance(message, dict) else None
            for block in content if isinstance(content, list) else []:
                if isinstance(block, dict) and block.get("type") == "tool_use" and block.get("name") == "Skill":
                    found.add(str((block.get("input") or {}).get("skill", "")).split(":")[-1])
        for match in SKILL_TEXT.findall(line):
            found.add(match.split(":")[-1])


def _cache_file(path: Path) -> Path:
    return CACHE_DIR / ("skills-" + hashlib.sha1(str(path.resolve()).encode("utf-8")).hexdigest()[:16] + ".json")


def loaded_skills(transcript_path: str) -> set[str]:
    found: set[str] = set()
    if not transcript_path:
        return found
    if re.match(r"^/[a-zA-Z]/", transcript_path):  # caminho do Git Bash (/c/...) no Windows
        transcript_path = transcript_path[1] + ":" + transcript_path[2:]
    path = Path(transcript_path)
    if not path.is_file():
        return found
    with path.open("rb") as handle:
        head = handle.read(HEAD_BYTES)
        size = path.stat().st_size
        head_id = hashlib.sha1(head).hexdigest()
        offset, cache = 0, _cache_file(path)
        try:
            saved = json.loads(cache.read_text(encoding="utf-8"))
            if saved.get("head") == head_id and 0 < int(saved.get("offset", 0)) <= size:
                offset, found = int(saved["offset"]), set(saved.get("found") or [])
        except (OSError, ValueError, TypeError):
            pass
        handle.seek(offset)
        chunk = handle.read()
    # Só avança o cache até a última linha completa; a linha final ainda em escrita é lida agora e de novo depois.
    complete = chunk.rfind(b"\n") + 1
    _scan(chunk[:complete].decode("utf-8", errors="replace"), found)
    if complete:
        try:
            CACHE_DIR.mkdir(parents=True, exist_ok=True)
            partial = cache.with_suffix(f".{os.getpid()}.tmp")  # hooks paralelos: troca atômica, sem JSON pela metade
            partial.write_text(json.dumps({"head": head_id, "offset": offset + complete, "found": sorted(found)}), encoding="utf-8")
            os.replace(partial, cache)
        except OSError:
            pass
    tail: set[str] = set()
    _scan(chunk[complete:].decode("utf-8", errors="replace"), tail)
    return found | tail


def command_of(tool_input) -> str:
    """Texto do comando de Bash/PowerShell (Claude Code) ou shell/exec_command (Codex, que pode mandar lista)."""
    if not isinstance(tool_input, dict):
        tool_input = {"command": tool_input}
    command = tool_input.get("command") or tool_input.get("cmd") or ""
    return " ".join(map(str, command)) if isinstance(command, list) else str(command or "")


def plain_search(segment: str) -> bool:
    """Segmento que só busca ou registra texto (o que ele cita não é executado)."""
    return bool(PLAIN_SEARCH.match(segment)) and not UNSAFE_IN_SEARCH.search(segment)


def respond(decision: str, reason: str) -> None:
    print(json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": decision,
                                             "permissionDecisionReason": reason}}, ensure_ascii=True))


def run(main, name: str) -> None:
    """Executa o hook com falha aberta: um defeito do hook não pode travar a sessão."""
    try:
        sys.exit(main())
    except SystemExit:
        raise
    except Exception as exc:
        print(f"{name}: ignorado por erro interno ({type(exc).__name__})", file=sys.stderr)
        sys.exit(0)
