"""Cria um branch de desenvolvimento no repositório Git do ADF sempre a partir do branch base (main) e confere antes do PR.

Regra: clients/tke/decisions/branch-adf-a-partir-da-main.md. O script:
1. lê o commit atual do branch base;
2. cria o branch novo com um único commit cujo pai é esse commit (nunca commit órfão);
3. confere que o pai é a base, que o diff contra a base traz só os arquivos enviados e nenhuma exclusão,
   e que o branch está 0 commits atrás; se algo falhar, para sem abrir PR;
4. com --abrir-pr, abre o PR para a base (sem revisores, auto-complete ou voto).

Os identificadores vêm de clients/tke/environment/adf-devops.json. O token vem da sessão az da pessoa,
fica só na memória do processo e nunca é impresso.

Uso:
  python scripts/devops/adf_branch.py --branch BI-123_desc --origem <pasta> [--mensagem-arquivo m.txt]
         [--abrir-pr --titulo "..." --descricao-arquivo pr.md] [--simular]
A pasta de origem tem o layout do repo (pipeline/, dataset/, linkedService/, trigger/, documentacao/ ...); cada arquivo
vira o mesmo caminho na raiz do repo. Arquivo que já existe na base entra como edição; o resto, como inclusão.
"""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ZERO = "0" * 40
DEVOPS_RESOURCE = "499b84ac-1321-427f-aa17-267ca6975798"


class Recusado(Exception):
    """Uma conferência obrigatória falhou; nada mais é feito."""


def montar_push(branch: str, base_id: str, arquivos: dict[str, str], existentes: set[str], mensagem: str) -> dict:
    if not base_id or base_id == ZERO:
        raise Recusado("commit da base ausente: o branch precisa partir da base")
    if not arquivos:
        raise Recusado("nenhum arquivo para enviar")
    changes = [{"changeType": "edit" if caminho in existentes else "add", "item": {"path": caminho},
                "newContent": {"content": conteudo, "contentType": "rawtext"}}
               for caminho, conteudo in sorted(arquivos.items())]
    return {"refUpdates": [{"name": f"refs/heads/{branch}", "oldObjectId": ZERO}],
            "commits": [{"comment": mensagem, "parents": [base_id], "changes": changes}]}


def conferir(commit: dict, base_id: str, diff: dict, esperados: set[str]) -> None:
    pais = commit.get("parents") or []
    if pais != [base_id]:
        raise Recusado(f"o pai do commit é {pais or 'nenhum'} e deveria ser a base {base_id[:8]}")
    mudancas = [c for c in diff.get("changes", []) if not c.get("item", {}).get("isFolder")]
    excluidos = sorted(c["item"]["path"] for c in mudancas if "delete" in str(c.get("changeType", "")).lower())
    if excluidos:
        raise Recusado(f"o diff contra a base exclui {len(excluidos)} arquivo(s), por exemplo {excluidos[:3]}")
    caminhos = {c["item"]["path"] for c in mudancas}
    if caminhos != esperados:
        extras, faltando = sorted(caminhos - esperados), sorted(esperados - caminhos)
        raise Recusado(f"o diff não bate com os arquivos enviados (extras {extras[:3]}, faltando {faltando[:3]})")
    if diff.get("behindCount", 0) != 0:
        raise Recusado(f"o branch está {diff.get('behindCount')} commit(s) atrás da base")


def ler_origem(origem: Path) -> dict[str, str]:
    arquivos = {}
    for p in sorted(origem.rglob("*")):
        if p.is_file() and "__pycache__" not in p.parts and p.suffix not in {".pyc"}:
            arquivos["/" + p.relative_to(origem).as_posix()] = p.read_text(encoding="utf-8")
    return arquivos


class DevOps:
    def __init__(self, org: str, projeto: str, repo: str, tenant: str | None):
        self.proj = f"https://dev.azure.com/{urllib.parse.quote(org, safe='')}/{urllib.parse.quote(projeto, safe='')}"
        self.root = f"{self.proj}/_apis/git/repositories/{urllib.parse.quote(repo, safe='')}"
        self.projeto = projeto
        az = shutil.which("az") or shutil.which("az.cmd")
        if not az:
            raise SystemExit("Azure CLI não encontrado; veja docs/security/authentication.md")
        cmd = [az, "account", "get-access-token", "--resource", DEVOPS_RESOURCE, "-o", "json"]
        if tenant:
            cmd += ["--tenant", tenant]
        out = subprocess.run(cmd, capture_output=True, text=True)
        if out.returncode != 0:
            raise SystemExit("sem sessão az válida para o Azure DevOps; faça o login no navegador e tente de novo")
        self._h = {"Authorization": "Bearer " + json.loads(out.stdout)["accessToken"], "Content-Type": "application/json"}

    def call(self, caminho: str, corpo=None, metodo: str | None = None):
        url = caminho if caminho.startswith("https://") else self.root + caminho
        dados = json.dumps(corpo).encode() if corpo is not None else None
        req = urllib.request.Request(url, data=dados, headers=self._h, method=metodo or ("POST" if dados else "GET"))
        try:
            with urllib.request.urlopen(req) as r:
                texto = r.read().decode("utf-8-sig")
                return json.loads(texto) if texto else {}
        except urllib.error.HTTPError as e:
            if e.code == 404 and metodo == "HEAD-ITEM":
                return None
            raise SystemExit(f"HTTP {e.code} em {url.split('?')[0]}")

    def ref(self, branch: str) -> str | None:
        valores = self.call(f"/refs?filter=heads/{urllib.parse.quote(branch)}&api-version=7.1").get("value", [])
        return next((v["objectId"] for v in valores if v["name"] == f"refs/heads/{branch}"), None)

    def existe(self, caminho: str, base: str) -> bool:
        url = f"/items?path={urllib.parse.quote(caminho)}&versionDescriptor.version={urllib.parse.quote(base)}&api-version=7.1"
        req = urllib.request.Request(self.root + url, headers=self._h)
        try:
            urllib.request.urlopen(req).close()
            return True
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return False
            raise SystemExit(f"HTTP {e.code} ao conferir {caminho}")


def main(argv=None) -> int:
    cfg = json.loads((ROOT / "clients/tke/environment/adf-devops.json").read_text(encoding="utf-8"))
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--branch", required=True)
    ap.add_argument("--origem", required=True, type=Path)
    ap.add_argument("--base", default=cfg.get("branch", "main"))
    ap.add_argument("--mensagem-arquivo", type=Path)
    ap.add_argument("--abrir-pr", action="store_true")
    ap.add_argument("--titulo")
    ap.add_argument("--descricao-arquivo", type=Path)
    ap.add_argument("--simular", action="store_true", help="só confere a base e os arquivos, sem criar nada")
    ap.add_argument("--org", default=cfg.get("organization"))
    ap.add_argument("--projeto", default=cfg.get("project"))
    ap.add_argument("--repo", default=cfg.get("repository"))
    ap.add_argument("--tenant", default=cfg.get("devops_tenant_id"))
    a = ap.parse_args(argv)
    if a.abrir_pr and not (a.titulo and a.descricao_arquivo):
        ap.error("--abrir-pr exige --titulo e --descricao-arquivo")

    arquivos = ler_origem(a.origem)
    dv = DevOps(a.org, a.projeto, a.repo, a.tenant)
    base_id = dv.ref(a.base)
    if not base_id:
        raise Recusado(f"branch base {a.base} não encontrado")
    if dv.ref(a.branch):
        raise Recusado(f"o branch {a.branch} já existe; escolha outro nome ou trate o existente com a pessoa")
    existentes = {c for c in arquivos if dv.existe(c, a.base)}
    print(f"base {a.base} = {base_id[:8]}; {len(arquivos)} arquivo(s): {len(arquivos) - len(existentes)} novo(s), "
          f"{len(existentes)} alterado(s)")
    if a.simular:
        return 0
    mensagem = a.mensagem_arquivo.read_text(encoding="utf-8") if a.mensagem_arquivo else f"{a.branch}: desenvolvimento"
    res = dv.call("/pushes?api-version=7.1", montar_push(a.branch, base_id, arquivos, existentes, mensagem))
    commit_id = res["commits"][0]["commitId"]
    commit = dv.call(f"/commits/{commit_id}?api-version=7.1")
    diff = dv.call(f"/diffs/commits?baseVersion={urllib.parse.quote(a.base)}&baseVersionType=branch"
                   f"&targetVersion={urllib.parse.quote(a.branch)}&targetVersionType=branch&api-version=7.1")
    conferir(commit, base_id, diff, set(arquivos))
    print(f"branch {a.branch} criado: commit {commit_id[:10]}, pai {base_id[:8]} ({a.base}), "
          f"diff só com os {len(arquivos)} arquivo(s) enviados, 0 exclusões, 0 atrás")
    if a.abrir_pr:
        pr = dv.call("/pullrequests?api-version=7.1", {
            "sourceRefName": f"refs/heads/{a.branch}", "targetRefName": f"refs/heads/{a.base}",
            "title": a.titulo, "description": a.descricao_arquivo.read_text(encoding="utf-8")})
        print(f"PR {pr['pullRequestId']} aberto: {dv.proj}/_git/{urllib.parse.quote(dv.projeto)}/pullrequest/{pr['pullRequestId']}")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Recusado as exc:
        print(f"RECUSADO: {exc}. Nenhum PR foi aberto; se o branch chegou a ser criado, ele fica sem PR até ser "
              "corrigido com a pessoa.", file=sys.stderr)
        sys.exit(2)
