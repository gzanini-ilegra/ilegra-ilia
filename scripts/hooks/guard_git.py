"""Hook PreToolUse (Bash/PowerShell) do Claude Code: exige a habilidade ilia-isolar-git antes de mexer em branches.

Regra do AGENTS.md: antes de criar, trocar, mergear ou remover branches e worktrees, carregar ilia-isolar-git.
Comandos só de leitura (status, log, diff, branch --list, worktree list) e commits passam livres. Falha aberta.

Regra clients/tke/decisions/branch-adf-a-partir-da-main.md (vale sempre, com ou sem a habilidade): branch órfão
(--orphan) e branch/commit criado pela API de pushes do Azure DevOps fora de scripts/devops/adf_branch.py são
bloqueados, também quando o conteúdo é escrito em arquivo (Write/Edit/apply_patch).
"""
from __future__ import annotations

import json
import os
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from hook_common import command_of, deferred_to_project as _deferred, loaded_skills, plain_search, respond, run  # noqa: E402

SKILL = "ilia-isolar-git"
CHANGING = re.compile(
    r"\bgit\s+(?:-C\s+\S+\s+)?(?:"
    r"switch\b|checkout\s+(?:-[bB]\b|\S+\s*$|\S+\s*[;&|])|merge\b|rebase\b|cherry-pick\b|stash\b|reset\s+--hard\b|clean\s+-\w*f"
    r"|branch\s+(?:-[dDmMcC]\b|--delete\b|--move\b|--copy\b|(?!-)\S+)"
    r"|worktree\s+(?:add|remove|move|prune)\b)")


SEGMENT = re.compile(r"\s*(?:;|&&|\|\||\n)\s*")
HELPER = "scripts/devops/adf_branch.py"
ORPHAN = re.compile(r"\bgit\s+(?:-C\s+\S+\s+)?(?:checkout|switch)\b[^;&|\n]*--orphan\b")
PUSH_API = re.compile(r"_apis/git/repositories\b.*?/pushes\b|[\"']/pushes\?|\brefUpdates\b", re.S)


def changes_branches(command: str) -> bool:
    """git commit -m "..." ou grep "git merge" só citam o texto; os demais segmentos são conferidos."""
    return any(CHANGING.search(s) for s in SEGMENT.split(command) if not plain_search(s))


def unsafe_branch_creation(text: str, path: str = "") -> str | None:
    """Nunca branch órfão; branch/commit por API de pushes só pelo script que põe o main como pai."""
    norm = path.replace("\\", "/")
    if norm.endswith(HELPER) or norm.endswith("tests/test_adf_branch.py") or norm.endswith("scripts/hooks/guard_git.py"):
        return None
    if ORPHAN.search(text):
        return "branch órfão (--orphan) é proibido: todo branch nasce do main"
    if PUSH_API.search(text) and HELPER not in text.replace("\\", "/"):
        return (f"criar branch/commit pela API de pushes do Azure DevOps só pelo {HELPER}, que põe o main como pai "
                "e confere o diff (sem exclusões) antes do PR")
    return None


def deferred_to_project() -> bool:
    return _deferred("guard_git.py")


def main() -> int:
    if deferred_to_project() or os.environ.get("ILIA_HOOKS") == "off":
        return 0
    event = json.load(sys.stdin)
    tool_input = event.get("tool_input") or {}
    command = command_of(tool_input)
    if isinstance(tool_input, dict):  # Write/Edit/apply_patch: o conteúdo escrito também passa pela regra do branch
        written = " ".join(str(tool_input.get(k) or "") for k in ("content", "new_string", "input", "patch"))
        path = str(tool_input.get("file_path") or tool_input.get("path") or "")
    else:
        written, path = "", ""
    unsafe = unsafe_branch_creation(command + " " + written, path)
    if unsafe:
        respond("deny", "Bloqueado (clients/tke/decisions/branch-adf-a-partir-da-main.md): " + unsafe + ".")
        return 0
    if not changes_branches(command) or SKILL in loaded_skills(event.get("transcript_path", "")):
        return 0
    reason = ("Bloqueado pela regra do AGENTS.md: este comando cria, troca, mergeia ou descarta branches/worktrees e a "
              f"habilidade {SKILL} não foi carregada nesta sessão. Carregue ilia:{SKILL} (ferramenta Skill no Claude Code; ${SKILL} no Codex), siga o "
              "preflight (git status, git worktree list) e tente de novo.")
    respond("deny", reason)
    return 0


if __name__ == "__main__":
    run(main, "guard_git")
