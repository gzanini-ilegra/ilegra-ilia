"""Registro dos recursos criados por uma tarefa (deliveries/<id>/task.json, chave recursos_criados).

Regra do AGENTS.md (escopo de escrita da tarefa): o agente altera ou exclui livremente só o que a própria
tarefa criou — branch, worktree, notebook, tabela, view, pasta, pipeline de QA. Cada recurso entra aqui no
momento em que é criado. A trava scripts/hooks/guard_destructive.py consulta este registro: comando
destrutivo sobre alvo registrado passa; sobre qualquer outro alvo pede a aprovação da pessoa.

Uso:
  python scripts/security/task_resources.py add --task <id> --tipo tabela --nome tke_qa.staging.vendas_req123 --ambiente qa
  python scripts/security/task_resources.py list [--task <id>]

Um nome terminado em * cobre o prefixo (ex.: uma pasta ou um schema de desenvolvimento da tarefa).
Ambiente prod nunca é aceito: produção segue CAB e publicação manual.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DELIVERIES = ROOT / "deliveries"
TIPOS = ("branch", "worktree", "notebook", "arquivo", "tabela", "view", "schema", "pasta", "pipeline", "dataset",
         "job", "outro")
AMBIENTES = ("local", "dev", "qa")


def normalize(name: str) -> str:
    return re.sub(r"[\"'`\[\]]", "", str(name).strip()).replace("\\", "/").rstrip("/").lower()


def registered(deliveries: Path = DELIVERIES) -> list[dict]:
    out = []
    for path in sorted(deliveries.glob("*/task.json")) if deliveries.exists() else []:
        try:
            task = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        for item in task.get("recursos_criados") or []:
            if isinstance(item, dict) and item.get("nome") and item.get("ambiente") in AMBIENTES:
                out.append({**item, "tarefa": task.get("id", path.parent.name)})
    return out


def owns(target: str, resources: list[dict]) -> bool:
    t = normalize(target)
    if not t:
        return False
    for item in resources:
        n = normalize(item["nome"])
        if n.endswith("*"):
            if t.startswith(n[:-1]):
                return True
        elif t == n or t.endswith("/" + n) or t.endswith("." + n) or n.endswith("/" + t) or t.startswith(n + "/"):
            return True
    return False


def add(task_id: str, tipo: str, nome: str, ambiente: str, nota: str = "", deliveries: Path = DELIVERIES) -> dict:
    if ambiente not in AMBIENTES:
        raise ValueError(f"ambiente {ambiente!r} não aceito; use {', '.join(AMBIENTES)} (produção não entra no registro)")
    if tipo not in TIPOS:
        raise ValueError(f"tipo {tipo!r} desconhecido; use {', '.join(TIPOS)}")
    if normalize(nome) in {"", "*"} or len(normalize(nome).rstrip("*")) < 3:
        raise ValueError("nome vazio ou genérico demais")
    path = deliveries / task_id / "task.json"
    if not path.is_file():
        raise ValueError(f"tarefa {task_id!r} não encontrada em deliveries/")
    task = json.loads(path.read_text(encoding="utf-8"))
    items = task.setdefault("recursos_criados", [])
    if any(normalize(i.get("nome", "")) == normalize(nome) and i.get("ambiente") == ambiente for i in items):
        return task
    now = datetime.now(timezone.utc).isoformat(timespec="seconds")
    items.append({"tipo": tipo, "nome": nome, "ambiente": ambiente, "criado_em": now, "nota": nota[:300]})
    task.setdefault("log", []).append({"at": now, "text": f"Recurso criado pela tarefa: {tipo} {nome} ({ambiente})."})
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(task, ensure_ascii=False, indent=2), encoding="utf-8")
    tmp.replace(path)
    return task


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("add")
    a.add_argument("--task", required=True)
    a.add_argument("--tipo", required=True, choices=TIPOS)
    a.add_argument("--nome", required=True)
    a.add_argument("--ambiente", required=True)
    a.add_argument("--nota", default="")
    lst = sub.add_parser("list")
    lst.add_argument("--task")
    args = parser.parse_args(argv)
    if args.cmd == "add":
        try:
            add(args.task, args.tipo, args.nome, args.ambiente, args.nota)
        except ValueError as exc:
            print(f"Recusado: {exc}", file=sys.stderr)
            return 2
        print(f"Registrado em deliveries/{args.task}/task.json: {args.tipo} {args.nome} ({args.ambiente})")
        return 0
    for item in registered():
        if not args.task or item["tarefa"] == args.task:
            print(f"{item['tarefa']}\t{item['ambiente']}\t{item['tipo']}\t{item['nome']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
