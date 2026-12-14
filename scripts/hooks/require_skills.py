"""Hook PreToolUse do Claude Code: bloqueia a escrita de artefatos sem a habilidade do recurso.

Regra do AGENTS.md ("Carregar habilidades antes de produzir artefatos"). Lê o evento no stdin,
classifica o arquivo (notebook Databricks, JSON do ADF e SQL) e procura no transcript
da sessão se uma das habilidades exigidas foi carregada. Se não foi, nega a ferramenta com o
motivo. Cobre Write/Edit, apply_patch do Codex e gravação por Bash/PowerShell (>, >>, tee,
Out-File, Set-Content, Add-Content). As pastas do próprio pacote (skills/, scripts/, tests/...)
só ficam isentas dentro do ILIA; num repositório de produto, scripts/ ou tests/ também valem.
Qualquer erro inesperado libera a escrita (fail-open) para não travar a sessão.
"""
from __future__ import annotations

import json
import os
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from hook_common import command_of, deferred_to_project as _deferred, loaded_skills, respond, run  # noqa: E402,F401

DATABRICKS = ("databricks-pyspark-batch", "databricks-spark-structured-streaming", "azure-databricks")
ADF = ("adf-authoring", "azure-data-factory")  # curadoria do JSON ou índice da plataforma
SQL = ("databricks-dbsql", "synapse-serverless-sql", "azure-synapse-analytics", "databricks-pyspark-batch")

PATCH_FILE = re.compile(r"^\*\*\* (?:Add|Update) File: (.+)$", re.M)

ADF_FOLDERS = {"pipeline", "dataset", "linkedservice", "trigger", "dataflow", "adf"}
PACKAGE_DIRS = {"skills", "dist", "tests", "capabilities", "docs", ".claude", "scripts"}
PACKAGE = Path(__file__).resolve().parents[2]  # scripts/hooks/require_skills.py -> raiz do pacote
WRITE_TARGET = re.compile(r"(?:(?<![<>&\d])>>?|\btee(?:\s+-a)?|\b(?:Out-File|Set-Content|Add-Content)"
                          r"(?:\s+-(?:FilePath|Path|LiteralPath))?)\s*[\"']?([^\s\"'|;&<>()]+)", re.I)


def package_roots() -> list[Path]:
    """Pasta do ILIA que roda o hook e, numa cópia instalada, a fonte viva apontada em .ilia/project.json."""
    roots = [PACKAGE]
    try:
        source = json.loads((PACKAGE / ".ilia/project.json").read_text(encoding="utf-8")).get("source_workspace")
        if source and Path(source).is_absolute():
            roots.append(Path(source).resolve())
    except (OSError, ValueError):
        pass
    return roots


def package_file(path: str, cwd: str = "") -> bool:
    """Arquivo das pastas do próprio pacote (habilidades, scripts, testes, docs): não é artefato de cliente."""
    target = Path(path)
    if not target.is_absolute():
        target = Path(cwd or os.getcwd()) / target
    target = target.resolve()
    for root in package_roots():
        try:
            rel = target.relative_to(root)
        except ValueError:
            continue
        if rel.parts and rel.parts[0].lower() in PACKAGE_DIRS:
            return True
    return False


def classify(path: str, text: str, cwd: str = "") -> tuple[str, tuple[str, ...]] | None:
    p = path.replace("\\", "/")
    low = p.lower()
    if package_file(path, cwd):
        return None
    name = low.rsplit("/", 1)[-1]
    parts = set(low.split("/")[:-1])
    if name.endswith(".ipynb"):
        return "notebook Databricks", DATABRICKS
    head = text.lower()[:2000]
    if name.endswith(".py") and ("# databricks notebook source" in head or parts & {"databricks", "notebooks"}
                                 or "from pyspark" in head or "import pyspark" in head):
        return "notebook Databricks", DATABRICKS
    if name.endswith(".json") and parts & ADF_FOLDERS:
        return "artefato do Data Factory", ADF
    if name.endswith(".sql"):
        return "SQL", SQL
    return None


def deferred_to_project(script: str = "require_skills.py") -> bool:
    return _deferred(script)


def main() -> int:
    if deferred_to_project() or os.environ.get("ILIA_HOOKS") == "off":
        return 0
    event = json.load(sys.stdin)
    tool_input = event.get("tool_input") or {}
    if not isinstance(tool_input, dict):
        tool_input = {"command": tool_input}
    targets = []
    file_path = tool_input.get("file_path") or tool_input.get("notebook_path") or ""
    if file_path:
        targets.append((file_path, tool_input.get("content") or tool_input.get("new_string") or tool_input.get("new_source") or ""))
    patch = tool_input.get("command") or tool_input.get("patch") or tool_input.get("input") or ""
    if isinstance(patch, list):
        patch = "\n".join(map(str, patch))
    if "*** Begin Patch" in str(patch):  # Codex: apply_patch traz os arquivos no próprio texto
        targets += [(f.strip(), str(patch)) for f in PATCH_FILE.findall(str(patch))]
    elif not file_path:  # Bash/PowerShell: arquivo gravado por redirecionamento ou cmdlet; o comando é o conteúdo
        command = command_of(tool_input)
        targets += [(f, command) for f in WRITE_TARGET.findall(command)]
    cwd = str(event.get("cwd") or "")
    kind = None
    for target, text in targets:
        if not text:
            try:
                text = Path(target).read_text(encoding="utf-8", errors="replace")[:2000]
            except OSError:
                text = ""
        kind = classify(target, text, cwd)
        if kind:
            break
    if not kind:
        return 0
    label, required = kind
    if loaded_skills(event.get("transcript_path", "")) & set(required):
        return 0
    reason = (
        f"Bloqueado pela regra do AGENTS.md: este arquivo é {label} e nenhuma das habilidades "
        f"{', '.join(required)} foi carregada nesta sessão. Carregue a habilidade (ferramenta Skill no Claude Code; $nome no Codex) "
        "(e o procedimento TKE, se for demanda do cliente) e tente de novo."
    )
    respond("deny", reason)
    return 0


if __name__ == "__main__":
    run(main, "require_skills")
