#!/usr/bin/env python3
"""Validacao local (somente stdlib) do template ADF de consumo de API REST.

Nao acessa Azure, nao publica e nao executa nada. Verifica a forma dos arquivos;
o comportamento em runtime so pode ser confirmado com execucao autorizada em QA.

Uso: python tests/validar_template.py
"""
import json
import re
import sys
from pathlib import Path

DOC = Path(__file__).resolve().parent.parent            # documentacao/template_api_rest
ENTREGA = DOC.parent.parent                              # raiz da entrega (adf/ + documentacao/)
ADF = ENTREGA / "adf"                                    # somente artefatos NOVOS (layout do repo do ADF)

# Recursos que JA existem no factory (metadados lidos do repo DataFactory-tk, branch main). Nao fazem parte da entrega:
# a validacao so confere que as referencias usam os parametros declarados abaixo.
EXTERNOS = {
    "dataset": {
        "ADLS_JSON": ["Container", "Folder", "File", "Encoding"],       # linked service Data_Lake (datalakeproduction01)
        "ADLS_JSON_QA": ["Container", "Folder", "File", "Encoding"],    # linked service QA_Data_Lake
    },
    "linkedService": {
        "Data_Lake": [], "QA_Data_Lake": [], "KV_DataFactory_tk": [], "Databricks_TKE": [],
    },
    "pipeline": {},
}


def definir_entrega(entrega):
    global ENTREGA, ADF, DOC
    ENTREGA = entrega
    ADF = entrega / "adf"
    DOC = entrega / "documentacao" / "template_api_rest"
ERROS = []
AVISOS = []
OK = []


def erro(msg):
    ERROS.append(msg)


def ok(msg):
    OK.append(msg)


# ----------------------------------------------------------------- carga
def carregar():
    recursos = {"pipeline": {}, "dataset": {}, "linkedService": {}}
    for pasta in recursos:
        for arq in sorted((ADF / pasta).glob("*.json")):
            try:
                dados = json.loads(arq.read_text(encoding="utf-8"))
            except Exception as exc:  # noqa: BLE001
                erro(f"{arq.name}: JSON invalido ({exc})")
                continue
            if dados.get("name") != arq.stem:
                erro(f"{arq.name}: name '{dados.get('name')}' difere do nome do arquivo")
            recursos[pasta][arq.stem] = dados
    for arq in sorted((DOC / "config").glob("*.json")):
        try:
            json.loads(arq.read_text(encoding="utf-8"))
        except Exception as exc:  # noqa: BLE001
            erro(f"config/{arq.name}: JSON invalido ({exc})")
    ok(f"JSON parseia: {sum(len(v) for v in recursos.values())} recursos ADF + config")
    return recursos


def percorrer(no):
    """Itera todos os dicts de uma estrutura JSON."""
    if isinstance(no, dict):
        yield no
        for v in no.values():
            yield from percorrer(v)
    elif isinstance(no, list):
        for v in no:
            yield from percorrer(v)


def strings(no):
    if isinstance(no, str):
        yield no
    elif isinstance(no, dict):
        for v in no.values():
            yield from strings(v)
    elif isinstance(no, list):
        for v in no:
            yield from strings(v)


# ----------------------------------------------------------------- referencias
def checar_referencias(rec):
    destino = {"PipelineReference": "pipeline", "DatasetReference": "dataset",
               "LinkedServiceReference": "linkedService"}
    for pasta, itens in rec.items():
        for nome, dados in itens.items():
            for d in percorrer(dados):
                tipo = d.get("type")
                if tipo in destino and "referenceName" in d:
                    alvo = d["referenceName"]
                    categoria = destino[tipo]
                    if alvo in rec[categoria]:
                        declarados = set(rec[categoria][alvo]["properties"].get("parameters", {}))
                    elif alvo in EXTERNOS[categoria]:
                        declarados = set(EXTERNOS[categoria][alvo])  # recurso que ja existe no factory
                        passados_ext = set(d.get("parameters", {}))
                        if passados_ext != declarados and (declarados or passados_ext):
                            erro(f"{pasta}/{nome}: parametros passados ao recurso existente '{alvo}' "
                                 f"{sorted(passados_ext)} != {sorted(declarados)}")
                        continue
                    else:
                        erro(f"{pasta}/{nome}: referencia {tipo} '{alvo}' nao existe nem consta da lista de recursos existentes")
                        continue
                    passados = set(d.get("parameters", {}))
                    if tipo != "PipelineReference" or "parameters" in d:
                        if passados and passados != declarados:
                            erro(f"{pasta}/{nome}: parametros passados a '{alvo}' {sorted(passados)} "
                                 f"!= declarados {sorted(declarados)}")
                        if not passados and declarados and tipo == "LinkedServiceReference":
                            erro(f"{pasta}/{nome}: '{alvo}' exige parametros {sorted(declarados)}")
            # ExecutePipeline passa parametros fora do PipelineReference
            for d in percorrer(dados):
                if d.get("type") == "ExecutePipeline":
                    tp = d["typeProperties"]
                    alvo = tp["pipeline"]["referenceName"]
                    if alvo in rec["pipeline"]:
                        declarados = set(rec["pipeline"][alvo]["properties"].get("parameters", {}))
                        passados = set(tp.get("parameters", {}))
                        faltam = {p for p in declarados - passados
                                  if "defaultValue" not in rec["pipeline"][alvo]["properties"]["parameters"][p]}
                        extras = passados - declarados
                        if faltam or extras:
                            erro(f"{nome}: ExecutePipeline -> {alvo}: faltam {sorted(faltam)} extras {sorted(extras)}")
    ok("referencias entre pipeline/dataset/linkedService e parametros passados conferem")


# ----------------------------------------------------------------- expressoes
def expr_bem_formada(texto):
    """Confere parenteses e aspas simples de uma expressao ADF (strings usam '' como escape)."""
    prof = 0
    i = 0
    em_str = False
    while i < len(texto):
        c = texto[i]
        if em_str:
            if c == "'":
                if i + 1 < len(texto) and texto[i + 1] == "'":
                    i += 1
                else:
                    em_str = False
        else:
            if c == "'":
                em_str = True
            elif c in "([":
                prof += 1
            elif c in ")]":
                prof -= 1
                if prof < 0:
                    return False
        i += 1
    return prof == 0 and not em_str


def expressoes(no):
    if isinstance(no, dict):
        if no.get("type") == "Expression" and isinstance(no.get("value"), str):
            yield no["value"]
        for v in no.values():
            yield from expressoes(v)
    elif isinstance(no, list):
        for v in no:
            yield from expressoes(v)
    elif isinstance(no, str) and no.startswith("@") and not no.startswith("@@"):
        yield no


def todas_atividades(lista):
    for a in lista:
        yield a
        tp = a.get("typeProperties", {})
        for chave in ("activities", "ifTrueActivities", "ifFalseActivities", "defaultActivities"):
            if chave in tp:
                yield from todas_atividades(tp[chave])
        for caso in tp.get("cases", []):
            yield from todas_atividades(caso.get("activities", []))


def checar_expressoes(rec):
    for nome, dados in rec["pipeline"].items():
        props = dados["properties"]
        atividades = list(todas_atividades(props["activities"]))
        nomes_ativ = {a["name"] for a in atividades}
        params = {p.lower() for p in props.get("parameters", {})}
        variaveis = set(props.get("variables", {}))
        ruins = 0
        for e in expressoes(props["activities"]):
            if not expr_bem_formada(e):
                erro(f"{nome}: expressao com parenteses/aspas desbalanceados: {e[:90]}...")
                ruins += 1
            for ref in re.findall(r"activity\('([^']+)'\)", e):
                if ref not in nomes_ativ:
                    erro(f"{nome}: expressao cita atividade inexistente '{ref}'")
            for ref in re.findall(r"variables\('([^']+)'\)", e):
                if ref not in variaveis:
                    erro(f"{nome}: expressao cita variavel nao declarada '{ref}'")
            for ref in re.findall(r"pipeline\(\)\.parameters\.([A-Za-z0-9_]+)", e):
                if ref.lower() not in params:
                    erro(f"{nome}: expressao cita parametro nao declarado '{ref}'")
        for a in atividades:
            if a["type"] == "SetVariable" and a["typeProperties"]["variableName"] not in variaveis:
                erro(f"{nome}/{a['name']}: SetVariable em variavel nao declarada")
    ok("expressoes: parenteses/aspas balanceados; activity()/variables()/parameters resolvem")


# ----------------------------------------------------------------- atividades
TIPOS_COM_POLICY = {"Copy", "Lookup", "WebActivity", "DatabricksNotebook", "SetVariable", "ExecutePipeline"}
TIPOS_COM_TIMEOUT = {"Copy", "Lookup", "WebActivity", "DatabricksNotebook"}


def checar_atividades(rec):
    for nome, dados in rec["pipeline"].items():
        props = dados["properties"]
        atividades = list(todas_atividades(props["activities"]))
        vistos = set()
        for a in atividades:
            n = a["name"]
            if n in vistos:
                erro(f"{nome}: nome de atividade duplicado '{n}'")
            vistos.add(n)
            if len(n) > 55:
                erro(f"{nome}: nome de atividade com mais de 55 caracteres '{n}'")
            t = a["type"]
            if t in TIPOS_COM_POLICY and "policy" not in a:
                erro(f"{nome}/{n}: atividade {t} sem policy")
            if t in TIPOS_COM_TIMEOUT:
                pol = a.get("policy", {})
                for campo in ("timeout", "retry", "retryIntervalInSeconds"):
                    if campo not in pol:
                        erro(f"{nome}/{n}: policy sem '{campo}' explicito")
            if t == "WebActivity" and not a.get("policy", {}).get("secureOutput"):
                erro(f"{nome}/{n}: Web activity de segredo sem secureOutput=true")
            if t == "ExecutePipeline" and a["typeProperties"].get("waitOnCompletion") is not True:
                erro(f"{nome}/{n}: ExecutePipeline sem waitOnCompletion=true")
            if t == "ForEach":
                tp = a["typeProperties"]
                bc = tp.get("batchCount")
                if bc is not None and (not isinstance(bc, int) or not 1 <= bc <= 50):
                    erro(f"{nome}/{n}: batchCount deve ser inteiro literal entre 1 e 50")
                if tp.get("isSequential") is False and bc is None:
                    erro(f"{nome}/{n}: ForEach paralelo sem batchCount explicito")
            if t == "Switch" and not any(x["type"] == "Fail" for x in a["typeProperties"].get("defaultActivities", [])):
                erro(f"{nome}/{n}: Switch sem default terminando em Fail")
            if t == "Fail":
                tp = a["typeProperties"]
                if "message" not in tp or "errorCode" not in tp:
                    erro(f"{nome}/{n}: Fail sem message/errorCode")
        ok_pol = [a["name"] for a in atividades if a["type"] in TIPOS_COM_POLICY]
        ok(f"{nome}: {len(atividades)} atividades; {len(ok_pol)} com policy explicita")


CONTROLES = {"IfCondition", "Switch", "ForEach", "Until"}


def checar_aninhamento(rec):
    """Regras de aninhamento do ADF: If/Switch nao contem If/Switch; ForEach/Until nao contem ForEach/Until."""
    def filhos(a):
        tp = a.get("typeProperties", {})
        for chave in ("activities", "ifTrueActivities", "ifFalseActivities", "defaultActivities"):
            yield from tp.get(chave, [])
        for caso in tp.get("cases", []):
            yield from caso.get("activities", [])

    def descer(nome, lista, pais):
        for a in lista:
            t = a["type"]
            if t in ("IfCondition", "Switch") and pais & {"IfCondition", "Switch"}:
                erro(f"{nome}/{a['name']}: {t} dentro de IfCondition/Switch (o ADF nao permite)")
            if t in ("ForEach", "Until") and pais & {"ForEach", "Until"}:
                erro(f"{nome}/{a['name']}: {t} dentro de ForEach/Until (o ADF nao permite)")
            if t in ("ForEach", "Until") and pais & {"IfCondition", "Switch"}:
                erro(f"{nome}/{a['name']}: {t} dentro de IfCondition/Switch (o ADF nao permite)")
            if t in CONTROLES:
                descer(nome, list(filhos(a)), pais | {t})

    for nome, dados in rec["pipeline"].items():
        descer(nome, dados["properties"]["activities"], set())
    ok("aninhamento: If/Switch nao contem If/Switch/ForEach/Until; ForEach/Until nao contem ForEach/Until")


def checar_falha(rec):
    """Nenhum caminho so Upon Failure pode terminar sem Fail activity."""
    def checar_lista(nome, lista):
        por_nome = {a["name"]: a for a in lista}
        dependentes = {a["name"]: [] for a in lista}
        for a in lista:
            for d in a.get("dependsOn", []):
                dependentes.setdefault(d["activity"], []).append((a, set(d["dependencyConditions"])))

        def termina_em_fail(a, vistos=()):
            if a["type"] == "Fail":
                return True
            seguintes = [x for x, _ in dependentes.get(a["name"], [])]
            if not seguintes:
                return False
            return all(termina_em_fail(x) for x in seguintes)

        for a in lista:
            for d in a.get("dependsOn", []):
                if set(d["dependencyConditions"]) == {"Failed"} and not termina_em_fail(a):
                    erro(f"{nome}/{a['name']}: caminho Upon Failure nao termina em Fail activity")
            tp = a.get("typeProperties", {})
            for chave in ("activities", "ifTrueActivities", "ifFalseActivities", "defaultActivities"):
                if chave in tp:
                    checar_lista(nome, tp[chave])
            for caso in tp.get("cases", []):
                checar_lista(nome, caso.get("activities", []))

    for nome, dados in rec["pipeline"].items():
        checar_lista(nome, dados["properties"]["activities"])
    ok("falha propagada: todo caminho Upon Failure termina em Fail activity")


# ----------------------------------------------------------------- segredos
PADROES_SEGREDO = [
    (re.compile(r"eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}"), "parece JWT"),
    (re.compile(r"(?i)accountkey\s*="), "AccountKey"),
    (re.compile(r"(?i)sharedaccesssignature|[?&]sig="), "SAS"),
    (re.compile(r"(?i)\bpassword\s*[=:]\s*[^<@\s]"), "password literal"),
    (re.compile(r"(?i)(client_?secret|api_?key|token)\s*[=:]\s*[A-Za-z0-9+/_-]{16,}"), "chave literal"),
    (re.compile(r"(?i)bearer\s+[A-Za-z0-9._-]{20,}"), "bearer literal"),
    (re.compile(r"^[A-Za-z0-9+/]{40,}={0,2}$"), "string longa tipo base64"),
]


def checar_segredos(rec):
    arquivos = list(ADF.glob("pipeline/*.json")) + list(ADF.glob("dataset/*.json")) + \
        list(ADF.glob("linkedService/*.json")) + list(DOC.glob("config/*.json"))
    for arq in arquivos:
        dados = json.loads(arq.read_text(encoding="utf-8"))
        for d in percorrer(dados):
            if d.get("type") == "SecureString":
                erro(f"{arq.name}: SecureString literal; use AzureKeyVaultSecret")
        for s in strings(dados):
            if s.startswith("@") or "<" in s:
                continue  # expressao ou placeholder
            for padrao, rotulo in PADROES_SEGREDO:
                if padrao.search(s):
                    erro(f"{arq.name}: string parece segredo ({rotulo}): {s[:20]}...")
    ok("nenhuma string parece segredo; sem SecureString literal")


# ----------------------------------------------------------------- schema
def mini_validar(valor, schema, raiz, caminho="$"):
    """Subconjunto de JSON Schema draft-07 usado pelo schema do config."""
    erros = []
    if "$ref" in schema:
        ref = schema["$ref"].lstrip("#/").split("/")
        alvo = raiz
        for p in ref:
            alvo = alvo[p]
        return mini_validar(valor, alvo, raiz, caminho)
    tipos = {"object": dict, "array": list, "string": str, "boolean": bool, "integer": int, "number": (int, float)}
    if "type" in schema:
        t = tipos[schema["type"]]
        if not isinstance(valor, t) or (schema["type"] in ("integer", "number") and isinstance(valor, bool)):
            return [f"{caminho}: tipo esperado {schema['type']}"]
    if "const" in schema and valor != schema["const"]:
        erros.append(f"{caminho}: esperado const {schema['const']!r}")
    if "enum" in schema and valor not in schema["enum"]:
        erros.append(f"{caminho}: {valor!r} fora de {schema['enum']}")
    if isinstance(valor, str):
        if "pattern" in schema and not re.search(schema["pattern"], valor):
            erros.append(f"{caminho}: nao casa com {schema['pattern']}")
        if "minLength" in schema and len(valor) < schema["minLength"]:
            erros.append(f"{caminho}: menor que minLength")
    if isinstance(valor, int) and not isinstance(valor, bool) and "minimum" in schema and valor < schema["minimum"]:
        erros.append(f"{caminho}: menor que minimum")
    if isinstance(valor, dict):
        for r in schema.get("required", []):
            if r not in valor:
                erros.append(f"{caminho}: falta '{r}'")
        props = schema.get("properties", {})
        for k, v in valor.items():
            if k in props:
                erros += mini_validar(v, props[k], raiz, f"{caminho}.{k}")
            elif isinstance(schema.get("additionalProperties"), dict):
                erros += mini_validar(v, schema["additionalProperties"], raiz, f"{caminho}.{k}")
            elif schema.get("additionalProperties") is False:
                erros.append(f"{caminho}: propriedade nao prevista '{k}'")
    if isinstance(valor, list):
        if "minItems" in schema and len(valor) < schema["minItems"]:
            erros.append(f"{caminho}: menos que minItems")
        if "items" in schema:
            for i, v in enumerate(valor):
                erros += mini_validar(v, schema["items"], raiz, f"{caminho}[{i}]")
    for sub in schema.get("allOf", []):
        if "if" in sub:
            if not mini_validar(valor, sub["if"], raiz, caminho):
                erros += mini_validar(valor, sub.get("then", {}), raiz, caminho)
        else:
            erros += mini_validar(valor, sub, raiz, caminho)
    return erros


def configs():
    """Exemplo + configs de teste (todo .json de config/ exceto o schema)."""
    return {a.name: json.loads(a.read_text(encoding="utf-8")) for a in sorted((DOC / "config").glob("*.json"))
            if a.name != "schema_config_api.json"}


def checar_config(rec):
    schema = json.loads((DOC / "config/schema_config_api.json").read_text(encoding="utf-8"))
    exemplo = json.loads((DOC / "config/exemplo_config_api.json").read_text(encoding="utf-8"))
    motor = "mini-validador stdlib"
    for nome_cfg, cfg in configs().items():
        try:
            import jsonschema  # type: ignore
            jsonschema.Draft7Validator(schema).validate(cfg)
            motor = "jsonschema"
        except ImportError:
            for e in mini_validar(cfg, schema, schema):
                erro(f"{nome_cfg}: {e}")
        except Exception as exc:  # noqa: BLE001
            erro(f"{nome_cfg}: nao valida: {str(exc).splitlines()[0]}")
            motor = "jsonschema"
    tipos = {e["paginacao"]["tipo"] for e in exemplo["endpoints"]}
    if len(tipos) < 3:
        erro("exemplo cobre menos de 3 tipos de paginacao")
    ok(f"{len(configs())} configs validam contra o schema ({motor}); tipos de paginacao no exemplo: {sorted(tipos)}")

    # o schema, o Switch do filho e a expressao de validacao devem listar os mesmos tipos
    enum_tipos = set(schema["definitions"]["endpoint"]["properties"]["paginacao"]["properties"]["tipo"]["enum"])
    filho = rec["pipeline"]["pl_api_rest_endpoint"]["properties"]["activities"]
    switch = next(a for a in filho if a["type"] == "Switch")
    casos = {c["value"] for c in switch["typeProperties"]["cases"]}
    if casos != enum_tipos:
        erro(f"Switch do filho {sorted(casos)} difere do enum do schema {sorted(enum_tipos)}")
    texto_val = json.dumps(filho[0])
    for t in enum_tipos:
        if f"'{t}'" not in texto_val:
            erro(f"validar_endpoint nao lista o tipo '{t}'")
    modos = set(schema["properties"]["paralelismo"]["properties"]["modo"]["enum"])
    def modos_foreach(acts, prefixo):
        return {a["name"][len(prefixo):] for a in acts if a["type"] == "ForEach" and a["name"].startswith(prefixo)}
    orq = rec["pipeline"]["pl_api_rest_orquestrador"]["properties"]["activities"]
    if modos_foreach(orq, "percorrer_endpoints_") != modos:
        erro("modos de paralelismo (ForEach do orquestrador) diferem do schema")
    lote = rec["pipeline"]["pl_api_rest_detalhe_lote"]["properties"]["activities"]
    modos_det = set(schema["definitions"]["endpoint"]["properties"]["detalhe"]["properties"]["paralelismo"]["enum"])
    if modos_foreach(lote, "percorrer_itens_") != modos_det:
        erro("modos de paralelismo do detalhe (ForEach do lote) diferem do schema")
    for acts, prefixo in ((orq, "percorrer_endpoints_"), (lote, "percorrer_itens_")):
        for a in acts:
            if a["type"] == "ForEach" and a["name"].startswith(prefixo):
                m = a["name"][len(prefixo):]
                if f"'{m}'), " not in a["typeProperties"]["items"]["value"] or "createArray()" not in a["typeProperties"]["items"]["value"]:
                    erro(f"{a['name']}: items deve receber a lista so quando o modo for '{m}'")
    tipos_aut = set(schema["properties"]["autenticacao"]["properties"]["tipo"]["enum"])
    for t in tipos_aut:
        if f"'{t}'" not in texto_val:
            erro(f"validar_endpoint nao lista o tipo de autenticacao '{t}'")
    ok("tipos de paginacao, autenticacao e modos de paralelismo consistentes entre schema e pipelines")


BLOCO_CREDENCIAL = ("obter_credencial", "iniciar_corpo_login", "ler_segredos_login", "obter_token")


def checar_bloco_credencial(rec):
    """Endpoint e lote obtem credencial/token com o mesmo bloco (o lote renova o token)."""
    def bloco(nome):
        acts = {a["name"]: a for a in rec["pipeline"][nome]["properties"]["activities"]}
        faltam = [n for n in BLOCO_CREDENCIAL if n not in acts]
        if faltam:
            erro(f"{nome}: bloco de credencial incompleto, faltam {faltam}")
            return None
        return [json.dumps({k: v for k, v in acts[n].items() if k != "dependsOn"}, sort_keys=True)
                for n in BLOCO_CREDENCIAL]
    a, b = bloco("pl_api_rest_endpoint"), bloco("pl_api_rest_detalhe_lote")
    if a and b and a != b:
        erro("bloco de credencial/token difere entre pl_api_rest_endpoint e pl_api_rest_detalhe_lote")
    for nome in ("pl_api_rest_endpoint", "pl_api_rest_detalhe_lote"):
        for at in todas_atividades(rec["pipeline"][nome]["properties"]["activities"]):
            if at["type"] == "SetVariable" and at["typeProperties"]["variableName"] in (
                    "corpo_login", "corpo_login_aux", "valor_cabecalho_auth") and not (
                    at["policy"].get("secureInput") and at["policy"].get("secureOutput")):
                erro(f"{nome}/{at['name']}: SetVariable de segredo sem secureInput/secureOutput")
    val = json.dumps(rec["pipeline"]["pl_api_rest_endpoint"]["properties"]["activities"][0])
    for token in ("token_login.url", "{id}"):
        if token not in val:
            erro(f"validar_endpoint nao contem a verificacao '{token}'")
    ok("bloco de credencial/token identico no endpoint e no lote; variaveis de segredo seguras; "
       "validar_endpoint cobre token_login e {id}")


# ----------------------------------------------------------------- regras TKE
def checar_regras_tke(rec):
    filho = rec["pipeline"]["pl_api_rest_endpoint"]["properties"]
    copias = [a for nome in ("pl_api_rest_endpoint", "pl_api_rest_detalhe_lote")
              for a in todas_atividades(rec["pipeline"][nome]["properties"]["activities"]) if a["type"] == "Copy"]
    for c in copias:
        tp = c["typeProperties"]
        if "translator" in tp:
            erro(f"{c['name']}: Copy com translator (ADF so ingere; sem mapping)")
        if tp["sink"]["type"] != "JsonSink":
            erro(f"{c['name']}: sink deve gravar JSON como entregue")
        saida = c["outputs"][0]["parameters"]["Container"]
        if "detalhe" in c["name"] and "lote" not in json.dumps(c["outputs"][0]["parameters"]["Folder"]):
            erro(f"{c['name']}: detalhe deve gravar em .../detalhe/lote=N")
        if "landing.container" not in saida or c["outputs"][0]["referenceName"] != "ADLS_JSON":
            erro(f"{c['name']}: destino deve ser o container da landing do config")
    if not any("run_id" in json.dumps(a["typeProperties"]) for a in todas_atividades(filho["activities"])
               if a["type"] == "SetVariable" and a["typeProperties"]["variableName"] == "diretorio_landing"):
        erro("caminho da landing nao contem run_id")
    if not any(a["type"] == "DatabricksNotebook" for a in todas_atividades(filho["activities"])):
        erro("filho sem Notebook de staging opcional")
    orq = json.dumps(rec["pipeline"]["pl_api_rest_orquestrador"])
    if "pipeline_config" not in orq or "pipeline().Pipeline" not in orq:
        erro("orquestrador nao le 05-system/pipeline_config/<nome da pipeline>")
    ok(f"regras TKE: {len(copias)} Copy sem mapping, sink JSON na landing, run_id no caminho, config por nome da pipeline")


# ----------------------------------------------------------------- campos obrigatorios (A1)
def _resolver(schema_raiz, no):
    while "$ref" in no:
        alvo = schema_raiz
        for p in no["$ref"].lstrip("#/").split("/"):
            alvo = alvo[p]
        no = alvo
    return no


def _obrigatorios(no):
    """required do no + required de qualquer 'then' condicional (campos por tipo de paginacao)."""
    req = set(no.get("required", []))
    for sub in no.get("allOf", []):
        req |= set(sub.get("then", {}).get("required", []))
    return req


def checar_campos_obrigatorios(rec):
    """O ADF avalia os dois ramos de if()/and()/or(): todo campo lido por expressao tem de ser obrigatorio no schema."""
    schema = json.loads((DOC / "config/schema_config_api.json").read_text(encoding="utf-8"))
    raiz_endpoint = schema["definitions"]["endpoint"]
    refs_vistas = set()
    for nome, dados in rec["pipeline"].items():
        for e in expressoes(dados["properties"]["activities"]):
            for alvo, caminho in re.findall(r"pipeline\(\)\.parameters\.(config|endpoint)((?:\.[A-Za-z_0-9]+)+)", e):
                no = schema if alvo == "config" else raiz_endpoint
                for seg in caminho.strip(".").split("."):
                    no = _resolver(schema, no)
                    if "properties" not in no:
                        break  # folha ou objeto livre (ex.: cabecalhos)
                    if seg not in no["properties"]:
                        erro(f"{nome}: expressao le {alvo}.{caminho.strip('.')} mas '{seg}' nao existe no schema")
                        break
                    if seg not in _obrigatorios(no):
                        erro(f"{nome}: expressao le campo opcional '{seg}' em {alvo}.{caminho.strip('.')} "
                             "(avaliacao eager: torne-o obrigatorio no schema)")
                    no = no["properties"][seg]
                refs_vistas.add((alvo, caminho))
    filho = rec["pipeline"]["pl_api_rest_endpoint"]["properties"]
    for v in ("valor_cabecalho_auth", "url_relativa", "diretorio_landing", "arquivo_landing", "corpo_login", "corpo_login_aux"):
        if "defaultValue" not in filho["variables"][v]:
            erro(f"pl_api_rest_endpoint: variavel '{v}' sem defaultValue")
    ok(f"campos lidos por expressao ({len(refs_vistas)} caminhos) sao obrigatorios no schema; variaveis com default")


# ----------------------------------------------------------------- regras de config (A5, A6, fim, A9, A10)
TIPOS_PAG = ["sem_paginacao", "link_header_rfc5988", "next_link_corpo", "next_link_header",
             "offset_limit", "numero_pagina", "cursor"]


def motivos_invalidos(cfg, ep, janela_inicio="2026-01-01", janela_fim="2026-01-02"):
    """Espelho Python das condicoes de validar_endpoint (usado para exemplo e testes negativos)."""
    m = []
    a = cfg["autenticacao"]
    cam = ep["caminho_relativo"]
    if ep["paginacao"]["tipo"] not in TIPOS_PAG:
        m.append("tipo_paginacao")
    if a["tipo"] not in ("nenhuma", "header_key_vault", "token_login"):
        m.append("autenticacao")
    if ep["metodo"] not in ("GET", "POST"):
        m.append("metodo")
    if ep["metodo"] == "POST" and ep.get("post_idempotente") is not True:
        m.append("post_sem_post_idempotente")
    if "{janela_inicio}" in cam and not janela_inicio:
        m.append("janela_inicio")
    if "{janela_fim}" in cam and not janela_fim:
        m.append("janela_fim")
    if ep["paginacao"]["tipo"] == "offset_limit" and "{offset}" not in cam:
        m.append("placeholder_offset")
    if ep["paginacao"]["tipo"] == "numero_pagina" and "{pagina}" not in cam:
        m.append("placeholder_pagina")
    if a["tipo"] != "nenhuma":
        kv = a["key_vault_url"]
        if not (kv.startswith("https://") and kv.endswith(".vault.azure.net") and "/" not in kv.replace("https://", "")):
            m.append("key_vault_url")
    if a["tipo"] == "token_login":
        tl = a["token_login"]
        if not tl["url"].startswith("https://") or not tl["segredos"]:
            m.append("token_login")
        for s in tl["segredos"]:
            if "{" + s["placeholder"] + "}" not in tl["corpo_modelo"]:
                m.append("placeholder_login_ausente_no_corpo")
    if ep["detalhe"]["ativo"] and "{id}" not in ep["detalhe"]["caminho_relativo"]:
        m.append("detalhe_sem_id")
    if ep["paginacao"]["tipo"] in ("offset_limit", "numero_pagina"):
        fim = ep["paginacao"].get("condicao_fim", {})
        if not fim.get("caminho") or not fim.get("operador"):
            m.append("condicao_fim_obrigatoria")
    return m


def _segundos(timespan):
    d = 0
    if "." in timespan.split(":")[0]:
        d, resto = timespan.split(".", 1)
        timespan = resto
    h, mi, s = (int(x) for x in timespan.split(":"))
    return int(d) * 86400 + h * 3600 + mi * 60 + s


def checar_regras_config(rec):
    exemplo = json.loads((DOC / "config/exemplo_config_api.json").read_text(encoding="utf-8"))
    for nome_cfg, cfg in configs().items():
        for ep in cfg["endpoints"]:
            for mot in motivos_invalidos(cfg, ep):
                erro(f"{nome_cfg}/{ep['nome']}: config reprovaria em validar_endpoint ({mot})")
    for ep in exemplo["endpoints"]:
        pg = ep["paginacao"]
        if pg["tipo"] == "offset_limit" and "{limite}" not in ep["caminho_relativo"]:
            erro(f"exemplo/{ep['nome']}: offset_limit deve usar {{limite}} (derivado de limites.itens_por_pagina)")
    filho = rec["pipeline"]["pl_api_rest_endpoint"]["properties"]["activities"]
    val = json.dumps(filho[0])
    for token in (".vault.azure.net", "startsWith(", "endsWith(", "post_idempotente", "'POST'"):
        if token not in val:
            erro(f"validar_endpoint nao contem a verificacao '{token}'")
    if "{limite}" not in json.dumps(next(a for a in filho if a["name"] == "definir_url_relativa")):
        erro("definir_url_relativa nao substitui {limite}")
    switch = next(a for a in filho if a["type"] == "Switch")
    for caso in switch["typeProperties"]["cases"]:
        cp = next(a for a in caso["activities"] if a["type"] == "Copy")
        regra = json.dumps(cp["typeProperties"]["source"]["paginationRules"])
        if caso["value"] in ("next_link_corpo", "cursor", "offset_limit", "numero_pagina") and "EndCondition" not in regra:
            erro(f"caso {caso['value']}: regra de paginacao sem EndCondition")
        if caso["value"] != "sem_paginacao" and "MaxRequestNumber" not in regra:
            erro(f"caso {caso['value']}: regra de paginacao sem MaxRequestNumber")
        nomes = {a["name"] for a in caso["activities"]}
        if "guardar_saida_" + caso["value"] not in nomes:
            erro(f"caso {caso['value']}: falta guardar_saida_* (saida do Copy para as verificacoes)")
    # verificacoes ficam fora do Switch (o ADF nao aceita IfCondition dentro de Switch), em cadeia apos ele
    topo = {a["name"]: a for a in filho}
    cadeia = ["paginar_e_copiar", "verificar_metrica", "verificar_minimo", "verificar_contagem", "verificar_truncamento"]
    for antes, depois in zip(cadeia, cadeia[1:]):
        if depois not in topo:
            erro(f"falta {depois} apos paginar_e_copiar" + (" (verificacao de truncamento)" if "trunc" in depois else ""))
        elif [d["activity"] for d in topo[depois].get("dependsOn", [])] != [antes]:
            erro(f"{depois} deve depender so de {antes}")
    if "condicao_fim" not in val:
        erro("validar_endpoint nao contem a verificacao 'condicao_fim'")
    # A9: pior caso max_requisicoes x (timeout + intervalo) contra o timeout do Copy
    copy_timeout = None
    for a in todas_atividades(filho):
        if a["type"] == "Copy":
            copy_timeout = _segundos(a["policy"]["timeout"])
            break
    for ep in exemplo["endpoints"]:
        if ep["paginacao"]["tipo"] == "sem_paginacao":
            continue
        lim = ep["limites"]
        pior = lim["max_requisicoes"] * (_segundos(lim["timeout_requisicao"]) + _segundos(lim["intervalo_requisicoes"]))
        if pior > copy_timeout:
            AVISOS.append(f"exemplo/{ep['nome']}: pior caso {lim['max_requisicoes']} x "
                          f"({lim['timeout_requisicao']} + {lim['intervalo_requisicoes']}) = {pior}s excede o timeout do "
                          f"Copy ({copy_timeout}s); limite teorico, confira o volume real ou ajuste o timeout do Copy")
    ok("regras de config: validar_endpoint (A5 Key Vault, A6 POST), EndCondition/MaxRequestNumber por caso, "
       "verificacoes de metrica/minimo/truncamento, {limite}, aviso de timeout")


def checar_layout_adf(rec):
    """Layout de repo do ADF: so artefatos novos, sem placeholder, com folder, sem recursos que ja existem."""
    for pasta, itens in rec.items():
        for nome in itens:
            for ext in EXTERNOS[pasta]:
                if nome == ext:
                    erro(f"adf/{pasta}/{nome}.json ja existe no factory e nao deve ser entregue")
    for arq in sorted(ADF.glob("*/*.json")):
        texto = arq.read_text(encoding="utf-8")
        if re.search(r"<[A-Za-z_][A-Za-z0-9_ ]*>", texto):
            erro(f"adf/{arq.parent.name}/{arq.name}: placeholder <...> nao permitido em artefato do ADF")
    for pasta in ("pipeline", "dataset"):
        for nome, dados in rec[pasta].items():
            if dados["properties"].get("folder", {}).get("name") != "Templates/API REST":
                erro(f"{pasta}/{nome}: falta properties.folder.name = 'Templates/API REST'")
    extras = [p.name for p in ADF.iterdir() if p.name not in ("pipeline", "dataset", "linkedService")]
    if extras:
        erro(f"adf/ contem itens fora do layout: {extras}")
    # uso dos recursos existentes
    texto_pipes = json.dumps(rec["pipeline"])
    for token in ('"ADLS_JSON"', '"Databricks_TKE"'):
        if token not in texto_pipes:
            erro(f"pipelines nao usam {token}")
    for nome, dados in rec["linkedService"].items():
        for d in percorrer(dados):
            if d.get("type") == "LinkedServiceReference" and d.get("referenceName") not in ("KV_DataFactory_tk",):
                erro(f"linkedService/{nome}: referencia inesperada '{d.get('referenceName')}'")
    for p in percorrer(rec["pipeline"]):
        if p.get("referenceName") == "ADLS_JSON" and p.get("parameters", {}).get("Encoding") != "UTF-8":
            erro("uso de ADLS_JSON sem Encoding 'UTF-8'")
    ok("layout adf/: so artefatos novos, sem placeholder <...>, folder 'Templates/API REST', "
       "ADLS_JSON/Databricks_TKE/KV_DataFactory_tk como referencias existentes")


def executar_checagens():
    rec = carregar()
    if not ERROS:
        checar_layout_adf(rec)
        checar_referencias(rec)
        checar_expressoes(rec)
        checar_atividades(rec)
        checar_aninhamento(rec)
        checar_falha(rec)
        checar_segredos(rec)
        checar_config(rec)
        checar_bloco_credencial(rec)
        checar_campos_obrigatorios(rec)
        checar_regras_config(rec)
        checar_regras_tke(rec)


def autoteste():
    """Testes negativos: cada mutacao precisa ser reprovada pela checagem correspondente."""
    import copy
    import shutil
    import tempfile
    entrega_real = ENTREGA
    casos = []

    def mut_json(rel, fn):
        def aplicar(base):
            p = base / rel
            d = json.loads(p.read_text(encoding="utf-8"))
            fn(d)
            p.write_text(json.dumps(d), encoding="utf-8")
        return aplicar

    def achar(lista, nome):
        for a in todas_atividades(lista):
            if a["name"] == nome:
                return a

    exemplo_rel = "documentacao/template_api_rest/config/exemplo_config_api.json"
    casos.append(("A1 campo de autenticacao opcional", "campo opcional|nao valida|falta",
                  mut_json("documentacao/template_api_rest/config/schema_config_api.json", lambda s: s["properties"]["autenticacao"].update(required=["tipo"]))))
    casos.append(("A1 metrica opcional", "campo opcional|nao valida|falta",
                  mut_json("documentacao/template_api_rest/config/schema_config_api.json", lambda s: s["definitions"]["endpoint"]["properties"]["validacao"].update(required=["exigir_resposta", "minimo"]))))
    casos.append(("A1 variavel sem default", "sem defaultValue",
                  mut_json("adf/pipeline/pl_api_rest_endpoint.json", lambda p: p["properties"]["variables"]["valor_cabecalho_auth"].pop("defaultValue"))))
    casos.append(("A4 cursor sem EndCondition", "sem EndCondition",
                  mut_json("adf/pipeline/pl_api_rest_endpoint.json", lambda p: next(
                      c for c in achar(p["properties"]["activities"], "paginar_e_copiar")["typeProperties"]["cases"] if c["value"] == "cursor")["activities"][0]["typeProperties"]["source"].update(
                      paginationRules={"value": "@json('{}')", "type": "Expression"}))))
    casos.append(("A5 validar_endpoint sem checagem do cofre", "validar_endpoint nao contem",
                  mut_json("adf/pipeline/pl_api_rest_endpoint.json", lambda p: achar(p["properties"]["activities"], "validar_endpoint")["typeProperties"]["expression"].update(
                      value=achar(p["properties"]["activities"], "validar_endpoint")["typeProperties"]["expression"]["value"].replace(".vault.azure.net", "")))))
    casos.append(("A5 config com URL de cofre invalida", "reprovaria em validar_endpoint|nao casa|vault",
                  mut_json(exemplo_rel, lambda x: x["autenticacao"].update(key_vault_url="http://cofre.exemplo.net/x"))))
    casos.append(("A6 POST sem post_idempotente", "post_sem_post_idempotente|post_idempotente|nao casa",
                  mut_json(exemplo_rel, lambda x: x["endpoints"][0].update(metodo="POST", post_idempotente=False))))
    casos.append(("A6 validar_endpoint sem regra de POST", "validar_endpoint nao contem",
                  mut_json("adf/pipeline/pl_api_rest_endpoint.json", lambda p: achar(p["properties"]["activities"], "validar_endpoint")["typeProperties"]["expression"].update(
                      value=achar(p["properties"]["activities"], "validar_endpoint")["typeProperties"]["expression"]["value"].replace("post_idempotente", "x")))))
    casos.append(("A4 offset sem condicao_fim", "condicao_fim|reprovaria|falta",
                  mut_json(exemplo_rel, lambda x: x["endpoints"][0]["paginacao"].update(condicao_fim={"caminho": "", "operador": ""}))))
    casos.append(("A10 offset sem {limite}", "limite",
                  mut_json(exemplo_rel, lambda x: x["endpoints"][0].update(caminho_relativo="/v1/pedidos?limite=500&deslocamento={offset}"))))
    casos.append(("A3 sem verificacao de truncamento", "truncamento",
                  mut_json("adf/pipeline/pl_api_rest_endpoint.json", lambda p: p["properties"].update(
                      activities=[a for a in p["properties"]["activities"] if a["name"] != "verificar_truncamento"]))))
    casos.append(("ForEach dentro de Switch", "dentro de IfCondition/Switch",
                  mut_json("adf/pipeline/pl_api_rest_endpoint.json", lambda p: achar(p["properties"]["activities"], "paginar_e_copiar")["typeProperties"]["cases"][0]["activities"].append(
                      {"name": "foreach_aninhado", "type": "ForEach", "dependsOn": [], "typeProperties": {"isSequential": True, "items": {"value": "@createArray()", "type": "Expression"}, "activities": []}}))))
    casos.append(("If dentro de Switch", "dentro de IfCondition/Switch",
                  mut_json("adf/pipeline/pl_api_rest_endpoint.json", lambda p: achar(p["properties"]["activities"], "paginar_e_copiar")["typeProperties"]["cases"][0]["activities"].append(
                      {"name": "if_aninhado", "type": "IfCondition", "dependsOn": [], "typeProperties": {"expression": {"value": "@true", "type": "Expression"}, "ifTrueActivities": []}}))))
    casos.append(("segredo literal", "parece segredo",
                  mut_json("adf/linkedService/ls_api_rest_oauth2.json", lambda k: k["properties"]["typeProperties"].update(password="Bear" + "er " + "q" * 32))))
    casos.append(("caminho Upon Failure sem Fail", "nao termina em Fail",
                  mut_json("adf/pipeline/pl_api_rest_endpoint.json", lambda p: achar(p["properties"]["activities"], "falha_copiar_cursor").update(
                      type="SetVariable", policy={}, typeProperties={"variableName": "url_relativa", "value": "x"}))))
    def mut_texto(rel, fn):
        def aplicar(base):
            p = base / rel
            p.write_text(fn(p.read_text(encoding="utf-8")), encoding="utf-8")
        return aplicar

    def criar(rel, conteudo):
        def aplicar(base):
            (base / rel).write_text(conteudo, encoding="utf-8")
        return aplicar

    casos.append(("placeholder <...> em artefato do ADF", "placeholder",
                  mut_texto("adf/pipeline/pl_api_rest_orquestrador.json", lambda t: t.replace('"05-system"', '"<CONTAINER_DO_AMBIENTE>"'))))
    casos.append(("pipeline sem folder", "folder",
                  mut_json("adf/pipeline/pl_api_rest_endpoint.json", lambda p: p["properties"].pop("folder"))))
    casos.append(("dataset existente (ADLS_JSON) entregue por engano", "ja existe no factory",
                  criar("adf/dataset/ADLS_JSON.json", json.dumps({"name": "ADLS_JSON", "properties": {"type": "Json", "folder": {"name": "Templates/API REST"}, "activities": []}}))))
    casos.append(("parametro errado para ADLS_JSON", "ADLS_JSON",
                  mut_texto("adf/pipeline/pl_api_rest_orquestrador.json", lambda t: t.replace('"Folder"', '"Diretorio"'))))
    casos.append(("referencia a recurso desconhecido", "nao existe nem consta",
                  mut_texto("adf/pipeline/pl_api_rest_endpoint.json", lambda t: t.replace("Databricks_TKE", "Databricks_Outro"))))
    teste_rel = "documentacao/template_api_rest/config/pl_teste_api_rest_esales_propostas.json"
    casos.append(("token_login sem segredos", "token_login|minItems|reprovaria|non-empty|too short",
                  mut_json(teste_rel, lambda x: x["autenticacao"]["token_login"].update(segredos=[]))))
    casos.append(("placeholder do login fora do corpo", "placeholder_login_ausente_no_corpo",
                  mut_json(teste_rel, lambda x: x["autenticacao"]["token_login"].update(corpo_modelo="{}"))))
    casos.append(("detalhe ativo sem {id}", "detalhe_sem_id|does not match|nao casa",
                  mut_json(exemplo_rel, lambda x: x["endpoints"][0]["detalhe"].update(caminho_relativo="/v1/pedidos"))))
    casos.append(("bloco de token divergente no lote", "bloco de credencial",
                  mut_json("adf/pipeline/pl_api_rest_detalhe_lote.json",
                           lambda p: achar(p["properties"]["activities"], "chamar_login")["policy"].update(retry=0))))
    casos.append(("token em SetVariable sem secureOutput", "sem secureInput/secureOutput|bloco de credencial",
                  mut_json("adf/pipeline/pl_api_rest_detalhe_lote.json",
                           lambda p: achar(p["properties"]["activities"], "guardar_token")["policy"].update(secureOutput=False))))
    casos.append(("validar_endpoint sem tipo token_login", "nao lista o tipo de autenticacao",
                  mut_json("adf/pipeline/pl_api_rest_endpoint.json", lambda p: achar(p["properties"]["activities"], "validar_endpoint")["typeProperties"]["expression"].update(
                      value=achar(p["properties"]["activities"], "validar_endpoint")["typeProperties"]["expression"]["value"].replace("'token_login'", "'x'")))))
    falhas = 0
    for rotulo, padrao, fn in casos:
        tmp = Path(tempfile.mkdtemp())
        shutil.copytree(entrega_real, tmp / "t", ignore=shutil.ignore_patterns("__pycache__"))
        base = tmp / "t"
        fn(base)
        definir_entrega(base)
        ERROS.clear(); OK.clear(); AVISOS.clear()
        try:
            executar_checagens()
        except Exception as exc:  # noqa: BLE001
            ERROS.append(f"excecao: {exc}")
        definir_entrega(entrega_real)
        pegou = [e for e in ERROS if re.search(padrao, e)]
        status = "REPROVOU (esperado)" if pegou else "NAO DETECTADO"
        if not pegou:
            falhas += 1
        print(f"  [{status}] {rotulo}" + (f" -> {pegou[0][:110]}" if pegou else f" | erros: {ERROS[:2]}"))
        shutil.rmtree(tmp, ignore_errors=True)
    ERROS.clear(); OK.clear(); AVISOS.clear()
    print(f"\nAutoteste negativo: {len(casos) - falhas}/{len(casos)} mutacoes detectadas")
    return 1 if falhas else 0


def main():
    print("VALIDACAO ESTRUTURAL (forma dos arquivos; nao prova comportamento em runtime nem substitui teste em QA)\n")
    if "--autoteste" in sys.argv:
        return autoteste()
    executar_checagens()
    for m in OK:
        print("OK   ", m)
    for m in AVISOS:
        print("AVISO", m)
    for m in ERROS:
        print("ERRO ", m)
    print(f"\nResultado da validacao estrutural: {'FALHOU' if ERROS else 'PASSOU'} "
          f"({len(OK)} verificacoes ok, {len(AVISOS)} avisos, {len(ERROS)} erros)")
    return 1 if ERROS else 0


if __name__ == "__main__":
    sys.exit(main())
