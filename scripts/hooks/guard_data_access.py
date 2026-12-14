"""Hook PreToolUse do Claude Code e do Codex: o agente não lê dados das fontes sem a pessoa autorizar.

Regra do SECURITY.md ("Dados das fontes: esquema e contagem por padrão; leitura de dados só com
autorização"). No Claude Code, abre a confirmação do próprio Claude Code (a pessoa aprova ou recusa o
comando, depois de o agente explicar na conversa o motivo, o que será lido, o ambiente e o limite). No
Codex (--codex), que não abre confirmação pelo hook, bloqueia. Intercepta:
* abrir arquivos de dados (CSV, Parquet, Excel, Avro...) e o _delta_log, que guarda min/max por coluna;
  ler só a primeira linha (cabeçalho) e contar linhas continuam liberados;
* clientes SQL e APIs de consulta diretos (sqlcmd, Invoke-Sqlcmd, pyodbc, /api/2.0/sql/statements...),
  porque o caminho para os bancos é scripts/security/schema_probe.py, que só aceita esquema e COUNT;
* bibliotecas que leem dados em comandos (read_csv, spark.read, duckdb...) e inferSchema;
* download de arquivos do lake (az storage ... download, azcopy, databricks fs cp/cat);

Dados sintéticos em pastas tests/, fixtures/, sinteticos/ ou synthetic/ ficam liberados. É uma trava
heurística (um script próprio que leia dados não é visto); a barreira real é a identidade sem SELECT.
Falha aberta, como os outros hooks.
"""
from __future__ import annotations

import json
import os
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from hook_common import command_of, deferred_to_project as _deferred, plain_search, respond, run  # noqa: E402

DATA_FILE = re.compile(r"[^\s\"'|;&<>]*?(?:\.(?:csv|tsv|psv|parquet|avro|orc|xlsx|xlsm|xlsb|xls|feather|arrow)\b"
                       r"|_delta_log[\\/][^\s\"'|;&<>]*)", re.I)
SYNTHETIC = re.compile(r"(?:^|[\\/])(?:tests?|fixtures|sinteticos|synthetic)[\\/]", re.I)
READER = re.compile(
    r"(?:^|[\s(|;&])(?:cat|type|gc|Get-Content|Import-Csv|ConvertFrom-Csv|head|tail|less|more|sed|awk|grep|egrep|rg|"
    r"findstr|Select-String|cut|sort|uniq|jq|xxd|od|strings|python3?|py|pandas|Import-Excel|code|notepad|bat)\b"
    r"|\bgit\s+(?:show|diff|log\s+-p|blame)\b", re.I)
HEADER_ONLY = re.compile(r"\bhead\s+(?:-n\s*1|-1|--lines=1)\b|-TotalCount\s+1\b|-First\s+1\b|-Head\s+1\b"
                         r"|\bwc\s+-l\b|Measure-Object\s+-Line\b|\bnrows\s*=\s*[01]\b", re.I)
QUERY = re.compile(
    r"\b(?:sqlcmd|bcp|Invoke-Sqlcmd|isql|irissession|psql|mysql|sqlplus|beeline|pyodbc|pymssql|jaydebeapi|"
    r"sqlalchemy|create_engine|databricks\.sql|databricks-sql-connector|spark\.sql|spark\.read|spark\.table|"
    r"read_csv|read_parquet|read_excel|read_table|read_sql|read_delta|pq\.read_table|duckdb|polars|inferSchema)\b"
    r"|/api/2\.0/sql/statements|\bdatabricks\s+(?:fs\s+(?:cat|cp|head)|sql|api\s+post\s+/api/2\.0/sql)\b"
    r"|\baz\s+storage\s+(?:blob|fs\s+file|file)\s+download(?:-batch)?\b|\bazcopy\s+(?:copy|cp|sync)\b"
    r"|\baz\s+synapse\s+sql\b|\bdbfs\s+(?:cp|cat)\b", re.I)
SEGMENT = re.compile(r"\s*(?:;|&&|\|\||\n)\s*")

RULE = ("Leitura de dados interceptada pela regra do SECURITY.md (esquema e contagem por padrão): {what}. "
        "Para esquema ou COUNT use scripts/security/schema_probe.py; de arquivo, leia só a primeira linha. "
        "Se o dado for mesmo necessário, pergunte antes à pessoa na conversa: motivo, o que será lido "
        "(tabela/endpoint, campos, filtro, limite), ambiente e que os valores não vão para arquivos.")
ASK = " Aprove só se a pessoa autorizou esta leitura na conversa."
CODEX = " No Codex a trava não abre confirmação: com o sim da pessoa, ela executa o comando ou aprova fora da trava."


def _is_data_file(path: str) -> bool:
    return bool(path) and bool(DATA_FILE.fullmatch(path.strip().strip("\"'"))) and not SYNTHETIC.search(path)


def check_read(tool_input: dict) -> str | None:
    path = str(tool_input.get("file_path") or "")
    if not _is_data_file(path):
        return None
    limit, offset = tool_input.get("limit"), tool_input.get("offset")
    if limit == 1 and offset in (None, 0, 1):  # só o cabeçalho
        return None
    return f"ler o conteúdo do arquivo de dados {Path(path).name}"


def check_grep(tool_input: dict) -> str | None:
    path = str(tool_input.get("path") or "")
    glob = str(tool_input.get("glob") or "")
    kind = str(tool_input.get("type") or "")
    if _is_data_file(path) or (DATA_FILE.search(glob) and not SYNTHETIC.search(path)) or kind.lower() in {"csv", "parquet"}:
        return "buscar texto dentro de arquivos de dados"
    return None


def check_command(command: str) -> str | None:
    if "schema_probe.py" in command and not QUERY.search(command.replace("schema_probe.py", "")):
        return None
    segments = SEGMENT.split(command)
    for segment in segments:  # grep "spark.read" só cita o nome; o arquivo de dados lido pela busca segue abaixo
        m = None if plain_search(segment) else QUERY.search(segment)
        if m:
            return f"consulta ou leitura de dados direta ({m.group(0).strip()})"
    for segment in segments:
        files = [f for f in DATA_FILE.findall(segment) if not SYNTHETIC.search(f)]
        if files and READER.search(segment) and not HEADER_ONLY.search(segment):
            return f"ler o conteúdo do arquivo de dados {Path(files[0].strip(chr(34) + chr(39))).name}"
    return None


def decide(event: dict) -> str | None:
    name = str(event.get("tool_name") or "")
    tool_input = event.get("tool_input") or {}
    if not isinstance(tool_input, dict):
        tool_input = {"command": tool_input}
    if name == "Read":
        return check_read(tool_input)
    if name == "Grep":
        return check_grep(tool_input)
    command = command_of(tool_input)
    return check_command(command) if command else None


def main() -> int:
    if _deferred("guard_data_access.py") or os.environ.get("ILIA_HOOKS") == "off":
        return 0
    what = decide(json.load(sys.stdin))
    if what:
        codex = "--codex" in sys.argv[1:]
        respond("deny" if codex else "ask", RULE.format(what=what) + (CODEX if codex else ASK))
    return 0


if __name__ == "__main__":
    run(main, "guard_data_access")
