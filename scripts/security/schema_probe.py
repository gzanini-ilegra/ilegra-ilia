"""Consulta só esquema e contagem nas bases. Nunca devolve linhas de dados.

Regra do SECURITY.md ("Dados das fontes: só esquema e contagem"). É o caminho que o agente usa para
se conectar a um banco ao desenvolver pipelines. Aceita apenas:

* esquema: SELECT sobre INFORMATION_SCHEMA, system.information_schema, sys.* ou %Dictionary.*,
  e DESCRIBE [TABLE|DETAIL] / SHOW (CATALOGS|SCHEMAS|TABLES|COLUMNS|CREATE TABLE);
* contagem: SELECT COUNT(*) FROM <tabela> [WHERE ...], com resultado de uma linha e um número.

Qualquer outra consulta é recusada antes de conectar. Conexões:

* --backend databricks --warehouse ID [--profile P]: Statement Execution API num SQL warehouse que já
  esteja ligado (não liga compute, salvo --allow-start). O token vem do Databricks CLI dentro do
  processo e não é impresso.
* --backend odbc --dsn NOME: DSN configurado no Windows (Synapse, SQL Server, Iris...). A credencial fica
  no DSN ou na autenticação integrada; connection string com senha não é aceita em argumento.

Uso: python scripts/security/schema_probe.py --backend databricks --warehouse abc --sql "SELECT ..."
     python scripts/security/schema_probe.py --check --sql "SELECT ..."   (só valida, não conecta)
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

MAX_SCHEMA_ROWS = 5000

FORBIDDEN = re.compile(
    r"\b(?:insert|update|delete|merge|drop|create|alter|truncate|grant|revoke|exec|execute|call|into|union|intersect|"
    r"except|openrowset|openquery|opendatasource|copy|declare|optimize|vacuum|read_files|cloud_files)\b", re.I)
COMMA_JOIN = re.compile(r"\bfrom\s+[^\s,()]+(?:\s+(?:as\s+)?\w+)?\s*,", re.I)
# Fontes de metadados aceitas numa consulta de esquema.
METADATA_SOURCE = re.compile(
    r"^(?:(?:`?[\w-]+`?|\"[\w-]+\"|\[[\w-]+\])\.)?(?:`?information_schema`?|\"information_schema\"|\[information_schema\])\.[\w`\"\[\]]+$"
    r"|^(?:\[?\w+\]?\.)?\[?sys\]?\.\[?\w+\]?$"
    r"|^\"?%dictionary\"?\.\"?\w+\"?$", re.I)
SOURCE = re.compile(r"\b(?:from|join)\s+((?:[`\"\[]?[%\w-]+[`\"\]]?\.){0,3}[`\"\[]?[%\w-]+[`\"\]]?)", re.I)
COUNT = re.compile(
    r"^select\s+(?:count|count_big)\s*\(\s*(?:\*|1)\s*\)(?:\s+(?:as\s+)?[\w\"`\[\]]+)?\s+"
    r"from\s+((?:[`\"\[]?[\w-]+[`\"\]]?\.){0,3}[`\"\[]?[\w-]+[`\"\]]?)(?:\s+(?:as\s+)?\w+)?(?:\s+where\s+(.+))?$", re.I | re.S)
DESCRIBE = re.compile(
    r"^(?:describe|desc)\s+(?:table\s+|detail\s+)?(?!extended\b|formatted\b|history\b)[\w`.\-]+$"
    r"|^show\s+(?:catalogs|databases|schemas|tables|views|columns|create\s+table)\b[\w\s`.\-'\"*]*$", re.I)


class Refused(ValueError):
    """A consulta não é só esquema nem só contagem."""


def _strip(sql: str) -> str:
    text = (sql or "").strip()
    while text.endswith(";"):
        text = text[:-1].rstrip()
    return text


def classify(sql: str) -> str:
    """Devolve 'schema' ou 'count'; levanta Refused para qualquer outra coisa."""
    text = _strip(sql)
    if not text:
        raise Refused("consulta vazia")
    if ";" in text or "--" in text or "/*" in text or "#" in text:
        raise Refused("comentários e mais de um comando não são aceitos")
    if DESCRIBE.match(text):
        return "schema"
    if not re.match(r"^select\b", text, re.I):
        raise Refused("só SELECT de metadados, SELECT COUNT(*), DESCRIBE ou SHOW")
    if FORBIDDEN.search(text):
        raise Refused(f"palavra não permitida: {FORBIDDEN.search(text).group(0)}")
    m = COUNT.match(text)
    if m:
        where = m.group(2) or ""
        if re.search(r"\bselect\b|\bgroup\s+by\b|\bhaving\b|\border\s+by\b|\bover\s*\(", where, re.I):
            raise Refused("COUNT aceita só WHERE simples, sem subconsulta, GROUP BY ou ORDER BY")
        return "count"
    if COMMA_JOIN.search(text):
        raise Refused("use JOIN explícito entre visões de metadados")
    sources = SOURCE.findall(text)
    if not sources:
        raise Refused("consulta sem FROM")
    for src in sources:
        if not METADATA_SOURCE.match(src):
            raise Refused(f"{src} não é uma visão de metadados: para dados, só SELECT COUNT(*)")
    return "schema"


def notice(kind: str, target: str) -> str:
    if kind == "count":
        return f"Conectando a {target} só para contar linhas. Nenhum dado é buscado, só o total."
    return f"Conectando a {target} só para ler o esquema. Nenhum dado é buscado."


def check_result(kind: str, columns: list[str], rows: list[list]) -> dict:
    """Confere que o resultado tem a forma esperada antes de mostrar."""
    if kind == "count":
        if len(rows) != 1 or len(rows[0]) != 1:
            raise Refused("o resultado da contagem não veio em uma linha e uma coluna; nada foi mostrado")
        try:
            return {"count": int(rows[0][0])}
        except (TypeError, ValueError):
            raise Refused("o resultado da contagem não é um número; nada foi mostrado")
    truncated = len(rows) > MAX_SCHEMA_ROWS
    return {"columns": columns, "rows": rows[:MAX_SCHEMA_ROWS], "truncated": truncated}


def _audit(entry: dict) -> None:
    base = Path(os.environ.get("LOCALAPPDATA") or Path.home() / ".local" / "state") / "ilia" / "audit"
    try:
        base.mkdir(parents=True, exist_ok=True)
        with (base / "schema_probe.jsonl").open("a", encoding="utf-8") as f:
            f.write(json.dumps({"at": datetime.now(timezone.utc).isoformat(timespec="seconds"), **entry},
                               ensure_ascii=False) + "\n")
    except OSError:
        pass


# ---- conexões -------------------------------------------------------------------------------------

def _databricks_token(profile: str | None) -> tuple[str, str]:
    exe = shutil.which("databricks")
    if not exe:
        raise RuntimeError("databricks_cli_missing")
    args = [exe, "auth", "token", "-o", "json"] + (["--profile", profile] if profile else [])
    p = subprocess.run(args, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=60)
    if p.returncode != 0:
        raise RuntimeError("databricks_login_required")
    data = json.loads(p.stdout)
    host = ""
    if profile or not os.environ.get("DATABRICKS_HOST"):
        env = subprocess.run([exe, "auth", "env", "-o", "json"] + (["--profile", profile] if profile else []),
                             capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=60)
        if env.returncode == 0:
            host = (json.loads(env.stdout).get("env") or {}).get("DATABRICKS_HOST", "")
    host = (host or os.environ.get("DATABRICKS_HOST", "")).rstrip("/")
    if not host:
        raise RuntimeError("databricks_host_unknown")
    return host, data["access_token"]


def _request(method: str, url: str, token: str, body: dict | None = None) -> dict:
    req = urllib.request.Request(url, data=json.dumps(body).encode() if body is not None else None, method=method,
                                 headers={"Authorization": "Bearer " + token, "Content-Type": "application/json",
                                          "User-Agent": "ilia-schema-probe/1"})
    try:
        with urllib.request.urlopen(req, timeout=90) as r:
            return json.loads(r.read() or b"{}")
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"http_{e.code}") from None


def run_databricks(sql: str, warehouse: str, profile: str | None, allow_start: bool) -> tuple[list[str], list[list]]:
    host, token = _databricks_token(profile)
    state = _request("GET", f"{host}/api/2.0/sql/warehouses/{warehouse}", token).get("state")
    if state != "RUNNING" and not allow_start:
        raise RuntimeError(f"warehouse_not_running ({state}); a consulta ligaria compute, use --allow-start com autorização")
    out = _request("POST", f"{host}/api/2.0/sql/statements", token, {
        "warehouse_id": warehouse, "statement": sql, "wait_timeout": "50s", "on_wait_timeout": "CANCEL",
        "disposition": "INLINE", "format": "JSON_ARRAY", "row_limit": MAX_SCHEMA_ROWS + 1})
    status = (out.get("status") or {}).get("state")
    if status != "SUCCEEDED":
        raise RuntimeError(f"statement_{(status or 'unknown').lower()}")
    columns = [c.get("name") for c in ((out.get("manifest") or {}).get("schema") or {}).get("columns") or []]
    return columns, (out.get("result") or {}).get("data_array") or []


def run_odbc(sql: str, dsn: str) -> tuple[list[str], list[list]]:
    try:
        import pyodbc  # noqa: PLC0415
    except ImportError:
        raise RuntimeError("pyodbc_missing (pip install pyodbc)") from None
    conn = pyodbc.connect(f"DSN={dsn}", readonly=True, autocommit=True, timeout=30)
    try:
        cur = conn.cursor()
        cur.execute(sql)
        columns = [d[0] for d in cur.description or []]
        rows = [list(r) for r in cur.fetchmany(MAX_SCHEMA_ROWS + 1)]
    finally:
        conn.close()
    return columns, rows


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Esquema e contagem, nunca linhas de dados.")
    ap.add_argument("--sql", required=True)
    ap.add_argument("--check", action="store_true", help="só valida a consulta, sem conectar")
    ap.add_argument("--backend", choices=("databricks", "odbc"))
    ap.add_argument("--warehouse")
    ap.add_argument("--profile")
    ap.add_argument("--dsn")
    ap.add_argument("--allow-start", action="store_true")
    a = ap.parse_args(argv)
    try:
        kind = classify(a.sql)
    except Refused as e:
        print(json.dumps({"status": "refused", "reason": str(e)}, ensure_ascii=False))
        return 2
    if a.check:
        print(json.dumps({"status": "ok", "kind": kind}, ensure_ascii=False))
        return 0
    if a.backend == "databricks" and a.warehouse:
        target = f"Databricks warehouse {a.warehouse}" + (f" (perfil {a.profile})" if a.profile else "")
    elif a.backend == "odbc" and a.dsn:
        target = f"DSN {a.dsn}"
    else:
        print(json.dumps({"status": "invalid_arguments", "reason": "informe --backend databricks --warehouse ou --backend odbc --dsn"}))
        return 2
    print(json.dumps({"aviso": notice(kind, target)}, ensure_ascii=False), flush=True)
    started = time.time()
    try:
        if a.backend == "databricks":
            columns, rows = run_databricks(_strip(a.sql), a.warehouse, a.profile, a.allow_start)
        else:
            columns, rows = run_odbc(_strip(a.sql), a.dsn)
        result = check_result(kind, columns, rows)
    except Refused as e:
        _audit({"target": target, "kind": kind, "sql": _strip(a.sql)[:600], "status": "refused_result"})
        print(json.dumps({"status": "refused", "reason": str(e)}, ensure_ascii=False))
        return 2
    except Exception as e:  # sem erro bruto: pode trazer contexto de autenticação
        reason = str(e) if isinstance(e, RuntimeError) else type(e).__name__
        _audit({"target": target, "kind": kind, "sql": _strip(a.sql)[:600], "status": "error", "reason": reason})
        print(json.dumps({"status": "error", "reason": reason}, ensure_ascii=False))
        return 1
    _audit({"target": target, "kind": kind, "sql": _strip(a.sql)[:600], "status": "ok",
            "rows": result.get("count", len(result.get("rows", []))), "seconds": round(time.time() - started, 1)})
    print(json.dumps({"status": "ok", "kind": kind, "target": target, **result}, ensure_ascii=False, default=str))
    return 0


if __name__ == "__main__":
    sys.exit(main())
