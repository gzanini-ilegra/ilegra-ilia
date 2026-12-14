"""Hook UserPromptSubmit do Claude Code: aponta as habilidades do assunto do pedido antes de o modelo agir.

O catálogo de habilidades que o Claude Code mostra ao modelo tem limite de tamanho; com as descrições longas das
habilidades oficiais, as do ILIA podem aparecer só pelo nome e não ser acionadas. Este hook lê o pedido, compara com
capabilities/skill-routing.json e injeta uma linha curta com as habilidades pertinentes ainda não carregadas na
conversa. Em pedido de desenvolvimento ('development' no JSON: criar, alterar, corrigir...) a linha é uma obrigação de
carregar antes de agir; em pergunta, uma sugestão. Não bloqueia nada, não acessa rede e falha aberto (sem aviso) em qualquer erro.
"""
from __future__ import annotations

import json
import os
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from hook_common import deferred_to_project as _deferred, loaded_skills, run  # noqa: E402

ROUTING = HERE.parents[1] / "capabilities" / "skill-routing.json"
MAX_SKILLS = 4  # o aviso precisa ser curto; acima disso o pedido é amplo e o modelo escolhe pelo catálogo


def match(prompt: str, rules: list[dict]) -> list[str]:
    found: list[str] = []
    for rule in rules:
        if re.search(rule["pattern"], prompt, re.I):
            found += [s for s in rule["skills"] if s not in found]
    return found


def developing(prompt: str, routing: dict) -> bool:
    """Pedido de desenvolvimento (criar, alterar, corrigir...): o aviso vira obrigação de carregar antes de agir."""
    pattern = routing.get("development")
    return bool(pattern and re.search(pattern, prompt, re.I))


def deferred_to_project() -> bool:
    return _deferred("skill_router.py")


OPTIONAL = HERE.parents[1] / "capabilities" / "optional-plugins.json"
MARKER = HERE.parents[1] / ".ilia" / "project.json"


def optional_skills() -> dict[str, str]:
    """Habilidade -> plugin opcional que a contém (capabilities/optional-plugins.json)."""
    try:
        data = json.loads(OPTIONAL.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    return {s: p["name"] for p in data.get("plugins", []) for s in p.get("skills", [])}


def plugin_installed(plugin: str, transcript_path: str) -> bool:
    """Lê só os registros locais de instalação do host da conversa (Codex se o transcript estiver em .codex)."""
    home = Path.home()
    if ".codex" in transcript_path.replace("\\", "/"):
        return (home / ".codex/plugins/cache/ilia-local" / plugin).is_dir()
    try:
        record = json.loads((home / ".claude/plugins/installed_plugins.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return False
    return f"{plugin}@ilia-local" in (record.get("plugins") or {})


def source_folder() -> str:
    try:
        source = json.loads(MARKER.read_text(encoding="utf-8")).get("source_workspace")
        return str(MARKER.parent.parent) if source == "." else source or "a pasta do ILIA"
    except (OSError, ValueError):
        return "a pasta do ILIA"


def main() -> int:
    if deferred_to_project() or os.environ.get("ILIA_HOOKS") == "off":
        return 0
    event = json.load(sys.stdin)
    prompt = str(event.get("prompt") or "")[:4000]
    if not prompt.strip():
        return 0
    routing = json.loads(ROUTING.read_text(encoding="utf-8"))
    rules = routing["rules"]
    wanted = match(prompt, rules)
    if not wanted:
        return 0
    transcript = str(event.get("transcript_path") or "")
    missing = [s for s in wanted if s not in loaded_skills(transcript)][:MAX_SKILLS]
    if not missing:
        return 0
    optional = optional_skills()
    ready, absent = [], {}
    for skill in missing:
        plugin = optional.get(skill)
        if plugin and not plugin_installed(plugin, transcript):
            absent.setdefault(plugin, []).append(skill)
        else:
            ready.append(f"{plugin or 'ilia'}:{skill}")
    notes = []
    if ready and developing(prompt, routing):
        notes.append("Roteador ILIA (obrigatório): pedido de desenvolvimento. Antes de ler código, editar ou rodar "
                     "comandos, carregue agora, sem esperar a pessoa pedir (Skill no Claude Code; $nome ou SKILL.md no "
                     "Codex): " + ", ".join(ready) + ". Só pule uma se o pedido apenas citar o termo, dizendo isso em "
                     "uma linha.")
    elif ready:
        notes.append("Roteador ILIA: se o pedido tratar destes assuntos, carregue antes de agir (Skill no Claude Code; "
                      "$nome ou SKILL.md no Codex): " + ", ".join(ready) + "; ignore as que não se aplicarem.")
    for plugin, skills in absent.items():
        notes.append(f"Roteador ILIA: o assunto pede {', '.join(skills)}, do plugin opcional {plugin}, não instalado. "
                     "Se o pedido tratar disso, pergunte antes se a pessoa quer instalar (na pasta "
                     f"{source_folder()}: python scripts/install_ilia.py --host all --extras; vale numa conversa nova) "
                     "e rode só com o sim; sem ele, avise que seguirá com conhecimento geral, sem a habilidade.")
    print(json.dumps({"hookSpecificOutput": {"hookEventName": "UserPromptSubmit", "additionalContext": " ".join(notes)}},
                     ensure_ascii=True))
    return 0


if __name__ == "__main__":
    run(main, "skill_router")
