"""Hook PreToolUse (Bash/PowerShell) do Claude Code e do Codex: escopo de escrita da tarefa.

Regra do AGENTS.md: o agente altera ou exclui livremente só o que a tarefa criou, registrado em
deliveries/<id>/task.json (recursos_criados, via scripts/security/task_resources.py). Comando destrutivo
sobre qualquer outro alvo — branch, notebook, tabela, pasta do lake, pipeline — precisa da aprovação da
pessoa, depois de o agente explicar na conversa o que muda e por que está fora da tarefa.

Intercepta: git (excluir/forçar branch, push --force/--delete, reset --hard, clean, worktree remove,
checkout/restore que descartam), SQL (DROP, TRUNCATE, DELETE, UPDATE, MERGE, ALTER, INSERT OVERWRITE,
CREATE OR REPLACE), PySpark (mode overwrite), Databricks CLI (delete/rm, import --overwrite), az (delete,
remove, update/set de ADF e storage) e o próprio registro (add). Alvo em produção sempre pede aprovação.

Claude Code: abre a confirmação (ask). Codex (--codex): bloqueia (deny). É heurístico e falha aberta:
um script que apague por conta própria não é visto. A barreira efetiva é a identidade e as permissões.
"""
from __future__ import annotations

import json
import os
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "security"))
from hook_common import command_of, deferred_to_project as _deferred, plain_search, respond, run  # noqa: E402
from task_resources import owns, registered  # noqa: E402

SEGMENT = re.compile(r"\s*(?:;|&&|\|\||\n)\s*")
NAME = r"((?:[`\"\[]?[\w${}\-/:]+[`\"\]]?\.?)+)"
PROD = re.compile(r"(?:^|[\W_])(?:prod|prd|production|producao)(?:$|[\W_])", re.I)

GIT_RULES = [  # (padrão, ação, grupo do alvo ou None quando o efeito não tem alvo registrável)
    (re.compile(r"\bgit\s+(?:-C\s+\S+\s+)?branch\s+(?:\S+\s+)*?(?:-[dD]|--delete)(?:\s+-f|\s+--force)?\s+(\S+)"), "excluir o branch", 1),
    (re.compile(r"\bgit\s+(?:-C\s+\S+\s+)?branch\s+(?:-[mMfC]|--move|--force)\s+(?:\S+\s+)?(\S+)"), "renomear/forçar o branch", 1),
    (re.compile(r"\bgit\s+(?:-C\s+\S+\s+)?push\s+(?:.*?\s)?(?:--delete|-d)\s+(?:\S+\s+)?(\S+)"), "excluir o branch remoto", 1),
    (re.compile(r"\bgit\s+(?:-C\s+\S+\s+)?push\s+\S+\s+:(\S+)"), "excluir o branch remoto", 1),
    (re.compile(r"\bgit\s+(?:-C\s+\S+\s+)?push\s+.*?(?:--force\b|-f\b|--force-with-lease)"), "reescrever histórico remoto (push --force)", None),
    (re.compile(r"\bgit\s+(?:-C\s+\S+\s+)?reset\s+--hard\b"), "descartar alterações (reset --hard)", None),
    (re.compile(r"\bgit\s+(?:-C\s+\S+\s+)?clean\s+-\w*f"), "apagar arquivos não versionados (git clean)", None),
    (re.compile(r"\bgit\s+(?:-C\s+\S+\s+)?(?:checkout|restore)\s+(?:\S+\s+)*?--\s"), "descartar alterações de arquivos", None),
    (re.compile(r"\bgit\s+(?:-C\s+\S+\s+)?stash\s+(?:drop|clear)\b"), "descartar stash", None),
    (re.compile(r"\bgit\s+(?:-C\s+\S+\s+)?worktree\s+remove\s+(?:--force\s+|-f\s+)*(\S+)"), "remover a worktree", 1),
]
SQL_RULES = [
    (re.compile(r"\bDROP\s+(?:TABLE|VIEW|SCHEMA|DATABASE|CATALOG|FUNCTION|VOLUME|MATERIALIZED\s+VIEW|EXTERNAL\s+TABLE|PROCEDURE)\s+(?:IF\s+EXISTS\s+)?" + NAME, re.I), "excluir"),
    (re.compile(r"\bTRUNCATE\s+TABLE\s+" + NAME, re.I), "esvaziar (TRUNCATE)"),
    (re.compile(r"\bDELETE\s+FROM\s+" + NAME, re.I), "apagar linhas (DELETE)"),
    (re.compile(r"\bUPDATE\s+" + NAME + r"\s+SET\b", re.I), "alterar linhas (UPDATE)"),
    (re.compile(r"\bMERGE\s+INTO\s+" + NAME, re.I), "alterar linhas (MERGE)"),
    (re.compile(r"\bALTER\s+(?:TABLE|VIEW|SCHEMA)\s+" + NAME, re.I), "alterar a estrutura (ALTER)"),
    (re.compile(r"\bINSERT\s+OVERWRITE\s+(?:TABLE\s+)?" + NAME, re.I), "sobrescrever (INSERT OVERWRITE)"),
    (re.compile(r"\b(?:CREATE\s+OR\s+REPLACE|REPLACE)\s+(?:TABLE|VIEW|MATERIALIZED\s+VIEW|FUNCTION)\s+" + NAME, re.I), "substituir (CREATE OR REPLACE)"),
    (re.compile(r"\bRESTORE\s+TABLE\s+" + NAME, re.I), "restaurar versão (RESTORE)"),
    (re.compile(r"\bVACUUM\s+" + NAME, re.I), "remover arquivos antigos (VACUUM)"),
]
SPARK_OVERWRITE = re.compile(r"mode\(\s*[\"']overwrite[\"']\s*\)(?:.*?(?:saveAsTable|insertInto|save)\(\s*[\"']([^\"']+)[\"'])?", re.I)
DBX = re.compile(r"\bdatabricks\s+(workspace|fs|jobs|pipelines|tables|schemas|catalogs|volumes|repos|clusters|"
                 r"warehouses|secrets|permissions)\s+(delete|rm|remove|reset|update|set-permissions|delete-scope|"
                 r"delete-secret|import|import-dir|mkdirs)\b(.*)", re.I)
AZ = re.compile(r"\baz\s+((?:datafactory|storage|synapse|databricks|sql|resource|role)\b[\w\s-]*?)\s+"
                r"(delete(?:-batch)?|remove|purge|update|set(?:-permission|-access-control)?|move)\b(.*)", re.I)
AZ_TARGET = re.compile(r"(?:--(?:name|path|pipeline-name|dataset-name|trigger-name|linked-service-name|file-system|"
                       r"container-name|directory|pattern|ids)|\s-n)\s+[\"']?([^\s\"']+)", re.I)
REGISTRY_ADD = re.compile(r"task_resources\.py\s+add\b.*?--nome\s+[\"']?([^\s\"']+)", re.I)

RULE = ("Escopo de escrita da tarefa (AGENTS.md): {what}. Só passa sem aprovação o que a própria tarefa criou e "
        "registrou em deliveries/<id>/task.json (scripts/security/task_resources.py). Antes de aprovar, o agente "
        "deve ter dito na conversa: o recurso, o ambiente, o que muda, se dá para desfazer e por que está fora da "
        "tarefa (ou que pertence a ela mas não foi registrado).")
ASK = " Aprove só se a pessoa pediu esta alteração na conversa."
CODEX = " No Codex a trava não abre confirmação: com o sim da pessoa, ela executa o comando ou aprova fora da trava."


def _detect(segment: str) -> list[tuple[str, str | None]]:
    """Ações destrutivas do segmento: (ação, alvo). Alvo None = efeito amplo, sempre pede aprovação."""
    found: list[tuple[str, str | None]] = []
    m = REGISTRY_ADD.search(segment)
    if m:
        return [("declarar que a tarefa criou", f"!{m.group(1)}")]  # '!' nunca casa com o registro
    for pattern, action, group in GIT_RULES:
        m = pattern.search(segment)
        if m and not (action == "excluir o branch" and m.group(1).startswith("-")):
            found.append((action, m.group(group) if group else None))
            break
    for pattern, action in SQL_RULES:
        for m in pattern.finditer(segment):
            found.append((f"{action} {m.group(1)}", m.group(1)))
    for m in SPARK_OVERWRITE.finditer(segment):
        found.append(("sobrescrever dados (mode overwrite)", m.group(1)))
    m = DBX.search(segment)
    if m:
        group, verb, rest = m.group(1).lower(), m.group(2).lower(), m.group(3)
        if verb not in ("import", "import-dir", "mkdirs") or re.search(r"--overwrite|-o\b", rest):
            args, skip = [], False
            for tok in rest.split():
                if skip:
                    skip = False
                elif tok.startswith("-"):
                    skip = "=" not in tok and tok not in ("--overwrite", "-o", "--recursive", "-r")
                else:
                    args.append(tok.strip("\"'"))
            target = args[-1] if verb == "import-dir" and args else (args[0] if args else None)
            found.append((f"databricks {group} {verb}", target))
    m = AZ.search(segment)
    if m:
        targets = AZ_TARGET.findall(m.group(3))
        found.append((f"az {m.group(1).strip()} {m.group(2)}", targets[-1] if targets else None))
    return found


def decide(event: dict, resources: list[dict] | None = None) -> str | None:
    command = command_of(event.get("tool_input") or {})
    if not command:
        return None
    resources = registered() if resources is None else resources
    outside = []
    for segment in SEGMENT.split(command):
        if plain_search(segment):  # grep "DROP TABLE" ou git commit -m "..." só citam o texto
            continue
        for action, target in _detect(segment):
            if target and target.startswith("!"):
                outside.append(f"{action} {target[1:]} (registro de recurso: confirme que nasceu nesta tarefa)")
            elif target is None:
                outside.append(action)
            elif PROD.search(target) or PROD.search(segment):
                outside.append(f"{action} — alvo em produção ({target})")
            elif not owns(target, resources):
                outside.append(f"{action} — {target} não está entre os recursos criados pela tarefa")
    return "; ".join(dict.fromkeys(outside)) if outside else None


def main() -> int:
    if _deferred("guard_destructive.py") or os.environ.get("ILIA_HOOKS") == "off":
        return 0
    what = decide(json.load(sys.stdin))
    if what:
        codex = "--codex" in sys.argv[1:]
        respond("deny" if codex else "ask", RULE.format(what=what) + (CODEX if codex else ASK))
    return 0


if __name__ == "__main__":
    run(main, "guard_destructive")
