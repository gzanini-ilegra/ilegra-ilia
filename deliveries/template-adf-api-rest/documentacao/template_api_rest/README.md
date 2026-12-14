# Template ADF: consumo padronizado de APIs REST

Estado: **implementação local (JSON), validada só de forma estrutural**. Nada foi publicado, depurado ou disparado no ADF. O comportamento em runtime está pendente de teste em QA (ver "Pendências, hipóteses de QA e bloqueio de produção").

> **Bloqueio de uso em produção:** a verificação de truncamento por `max_requisicoes` é uma heurística baseada em hipóteses sobre o output do Copy REST→JSON que a documentação não confirma. Não use o template em produção até o teste em QA confirmar (ou substituir) essa verificação. Detalhes abaixo.

## Objetivo

Um conjunto de pipelines, datasets e linked services genéricos para ingerir qualquer API REST em `01-landing`, guiado por um arquivo de config em `05-system/pipeline_config/`. Para uma nova API não se escreve pipeline: escreve-se o config (e, se houver, o notebook de staging).

## Por que este padrão (o ADF só ingere)

Decisão vigente da TKE (`clients/tke/decisions/adf-somente-ingestao.md`): o ADF traz o dado para o lake como a fonte entregou; tipagem, limpeza e deduplicação ficam no notebook de staging. Por isso o template:

- grava o JSON da API na landing **sem mapping**, sem conversão de formato e sem escrever em staging/curated (a landing é imutável);
- depois, opcionalmente, dispara o notebook de staging passando `run_id`, caminho da landing, janela e endpoint;
- mantém regras de tipo, negócio e linha inválida fora do ADF, onde são versionadas e revisadas no PR.

## Arquitetura e fluxo

```
pl_api_rest_orquestrador                       (uma pipeline por API, nomeada como o config)
 ├─ ler_config            Lookup  05-system/pipeline_config/<config_nome | nome da pipeline>.json
 ├─ validar_config        Fail se faltar chave obrigatória da raiz do config
 ├─ definir_data_referencia
 ├─ filtrar_endpoints     Filter: ativo = true e (endpoints_filtro vazio ou contém o nome)
 ├─ validar_endpoints_selecionados   Fail se nenhum endpoint restou
 ├─ validar_paralelismo     Fail se o modo for desconhecido
 └─ percorrer_endpoints_<modo>  4 ForEach (sequencial, 2, 5, 10); só o do modo recebe a lista, os outros iteram
                            lista vazia (o ADF não aceita ForEach dentro de Switch) -> ExecutePipeline (waitOnCompletion)
        └─ pl_api_rest_endpoint                 (um endpoint por execução)
            ├─ validar_endpoint          Fail: tipo/autenticação/método desconhecido, POST sem post_idempotente,
            │                            placeholder sem valor, URL de cofre fora de https://*.vault.azure.net
            ├─ definir_url_relativa / definir_diretorio_landing / definir_arquivo_landing
            ├─ obter_credencial          (header_key_vault) Web MSI -> Key Vault, secureOutput; SetVariable seguro
            ├─ iniciar_corpo_login / ler_segredos_login / obter_token
            │                            (token_login) ForEach lê cada segredo do cofre e o põe no corpo do login;
            │                            POST de login -> token no cabeçalho (tudo secureInput/secureOutput)
            ├─ paginar_e_copiar          Switch(tipo de paginação), por caso:
            │     Copy REST->JSON -> guardar_saida_* (saída do Copy numa variável) + falha_copiar_*
            ├─ verificar_metrica -> verificar_minimo -> verificar_contagem -> verificar_truncamento
            │     fora do Switch: o ADF não aceita IfCondition dentro de Switch. Leem a saída guardada com
            │     sentinela -1 (union) para chave ausente; contagem/truncamento só nos tipos paginados
            ├─ buscar_detalhe            (se detalhe.ativo) ExecutePipeline pl_api_rest_detalhe
            │     └─ pl_api_rest_detalhe   Lookup da lista gravada na landing -> ids -> ForEach de lotes
            │           └─ pl_api_rest_detalhe_lote   novo login/credencial -> validar_paralelismo_detalhe
            │                 -> percorrer_itens_<modo> (mesmo padrão do orquestrador): Copy GET {id} -> JSON por id em .../detalhe/lote=N/
            └─ executar_staging          (se parâmetro e config permitirem) Notebook Databricks + falha_notebook_staging
```

Layout da entrega (repo do ADF: só artefatos **novos** em `adf/`):

| Caminho | Papel |
|---|---|
| `adf/pipeline/pl_api_rest_orquestrador.json` | Lê config, filtra endpoints, aplica o paralelismo |
| `adf/pipeline/pl_api_rest_endpoint.json` | Filho: um endpoint (credencial/token, paginação, copy, verificações, detalhe, staging). 96 atividades (limite flexível do ADF: 120 por pipeline) |
| `adf/pipeline/pl_api_rest_detalhe.json` | Lê os ids da resposta do endpoint na landing, confere limites e divide em lotes |
| `adf/pipeline/pl_api_rest_detalhe_lote.json` | Um lote: obtém credencial/token próprio e busca o detalhe de cada id |
| `adf/dataset/ds_api_rest_anonimo.json` | Dataset REST genérico (`base_url`, `url_relativa`) |
| `adf/dataset/ds_api_rest_oauth2.json`, `ds_api_rest_msi.json` | Variantes opcionais por modo de autenticação |
| `adf/linkedService/ls_api_rest_anonimo.json` | RestService com `base_url` parametrizado (padrão do template) |
| `adf/linkedService/ls_api_rest_oauth2.json`, `ls_api_rest_msi.json` | Variantes opcionais (OAuth2 client credential com segredo em `KV_DataFactory_tk`; identidade gerenciada) |
| `documentacao/template_api_rest/README.md` | Este documento (destino Wiki) |
| `documentacao/template_api_rest/config/schema_config_api.json`, `exemplo_config_api.json` | JSON Schema do config e exemplo fictício (5 endpoints, 5 tipos de paginação, um com detalhe por id). O exemplo tem placeholders `<...>` porque vai para o lake, não para o ADF |
| `documentacao/template_api_rest/config/pl_teste_api_rest_esales_propostas.json` | Config de **teste** com a API de propostas do E-sales (login por token, lista C/U/D, detalhe por uuid). Não substitui a carga `Propostas de ON MI ADLS` |
| `documentacao/template_api_rest/tests/validar_template.py` | Validação estrutural local (sem Azure) e autoteste negativo (`--autoteste`) |

Pipelines e datasets novos ficam na pasta `Templates/API REST` do ADF Studio (`properties.folder.name`); linked services não têm pasta.

### Recursos que já existem no factory (não fazem parte da entrega)

Metadados lidos do repo `DataFactory-tk`, branch `main`. O template só os referencia:

| Recurso | Tipo | Uso no template |
|---|---|---|
| `ADLS_JSON` (linked service `Data_Lake` = `datalakeproduction01`; parâmetros `Container`, `Folder`, `File`, `Encoding`, todos string) | Dataset | Lookup do config (`05-system/pipeline_config/<nome>.json`) **e** sink da landing; `Encoding` = `UTF-8` |
| `ADLS_JSON_QA` (linked service `QA_Data_Lake`; mesmos parâmetros) | Dataset | Alternativa para testes em QA (ver abaixo) |
| `KV_DataFactory_tk` | Linked service (AzureKeyVault) | Segredos do `ls_api_rest_oauth2` |
| `Databricks_TKE` | Linked service (AzureDatabricks) | Notebook de staging |

**Como trocar para QA**: nos dois pontos que usam `ADLS_JSON` (atividade `ler_config` no orquestrador; saída dos 7 `copiar_landing_*` no filho), troque `"referenceName": "ADLS_JSON"` por `"ADLS_JSON_QA"`; os parâmetros são idênticos. Em QA o container do config e da landing segue o mesmo path relativo (`05-system`, `01-landing`) na conta `QA_Data_Lake`. O validador conhece os dois datasets como referências existentes (`EXTERNOS` em `tests/validar_template.py`).
Pendência: confirmar que `Databricks_TKE` (e o cluster que ele aponta) é o linked service correto para **novas cargas**; ele foi escolhido por já existir, não por decisão de arquitetura.


## Parâmetros do orquestrador

| Parâmetro | Tipo | Padrão | Uso |
|---|---|---|---|
| `config_nome` | string | `''` | Sobrescreve o nome do arquivo de config. Vazio usa `@pipeline().Pipeline`, como as demais pipelines TKE |
| `janela_inicio`, `janela_fim` | string | `''` | Janela incremental, injetada nos placeholders `{janela_inicio}`/`{janela_fim}` do `caminho_relativo` (URL-encoded). Vazio com placeholder presente falha em `validar_endpoint` |
| `data_referencia` | string | `''` | `yyyy-MM-dd`. Vazio usa a data do `TriggerTime` em `E. South America Standard Time` |
| `endpoints_filtro` | string | `''` | Lista separada por vírgula de `nome` de endpoints a executar. Se o filtro deixa a lista vazia, falha |
| `executar_staging` | bool | `true` | Liga/desliga o notebook de staging (soma-se a `endpoint.staging.executar`) |

`run_id` não é parâmetro: o orquestrador usa o próprio `pipeline().RunId` e o repassa a todos os filhos.

## Campos do config

Validados por `config/schema_config_api.json`. O arquivo contém **apenas referências** a segredos, nunca valores.

**Todo campo lido por expressão é obrigatório no schema.** O ADF pode avaliar os dois ramos de `if()`/`and()`/`or()`, e ler uma propriedade ausente falha a expressão. Por isso campos que não se aplicam ficam presentes e vazios (por exemplo, `autenticacao` com `tipo: nenhuma` traz `key_vault_url`, `segredo_nome`, `cabecalho_nome` e `cabecalho_prefixo` como `""`). O validador confere isso (ver "Validação").

Raiz: `versao_config`, `sistema` (snake_case, entra no caminho), `base_url` (HTTPS), `autenticacao`, `landing`, `paralelismo`, `endpoints[]`.

- `autenticacao.tipo`: `nenhuma`, `header_key_vault` ou `token_login`. `autenticacao.token_login` é sempre obrigatório (vazio fora de `token_login`); ver "Autenticação". Em `header_key_vault`: `key_vault_url` (somente `https://<cofre>.vault.azure.net`, sem caminho; qualquer outro valor falha em `validar_endpoint`), `segredo_nome`, `cabecalho_nome` (ex.: `Authorization`, `x-api-key`), `cabecalho_prefixo` (ex.: `Bearer `, ou vazio).
- `landing`: `container` (`01-landing`), `raiz` (pasta base), `padrao_arquivo_json` (`setOfObjects` ou `arrayOfObjects`).
- `paralelismo.modo`: `sequencial`, `paralelo_baixo` (2), `paralelo_medio` (5), `paralelo_alto` (10).

Por endpoint:

| Campo | Descrição |
|---|---|
| `detalhe` | Busca de detalhe por id (obrigatório; `ativo: false` com valores neutros quando não se aplica). Ver "Detalhe por id" |
| `nome`, `ativo` | Identificador (snake_case, entra no caminho e nos nomes de arquivo) e liga/desliga |
| `caminho_relativo` | Caminho + query, relativo à `base_url`. Placeholders: `{janela_inicio}`, `{janela_fim}`, `{data_referencia}`, `{limite}` (= `limites.itens_por_pagina`), e `{offset}`, `{pagina}` (consumidos pela regra de paginação) |
| `metodo`, `post_idempotente`, `corpo_requisicao` | `GET` ou `POST`. **POST só é aceito com `post_idempotente: true`**; sem isso `validar_endpoint` falha. O Copy tem retry e a pipeline pode ser reexecutada, então POST precisa ser consulta sem efeito colateral (ex.: busca com corpo). Use `false` e corpo `""` em GET |
| `cabecalhos` | Cabeçalhos **não secretos** adicionais. O conector ignora `Accept` e força `application/json` |
| `paginacao` | Ver abaixo |
| `limites.intervalo_requisicoes` | TimeSpan `hh:mm:ss` entre páginas (`requestInterval`) |
| `limites.timeout_requisicao` | TimeSpan `hh:mm:ss` para a API responder (`httpRequestTimeout`) |
| `limites.max_requisicoes` | Trava de páginas (`MaxRequestNumber`), obrigatória em todos os tipos paginados |
| `limites.itens_por_pagina` | Tamanho da página: alimenta `{limite}` na URL, o passo do `offset_limit` (RANGE) e a heurística de truncamento. É a fonte única; não há campo `passo` |
| `limites.rowscopied_representa` | `paginas` ou `itens`. **Hipótese de QA** sobre o que `rowsCopied` conta (ver truncamento) |
| `validacao` | `exigir_resposta` (bool), `metrica` (`dataWritten`, `rowsCopied`, `dataRead`), `minimo` (inteiro). Ver abaixo |
| `staging` | `executar` (bool) e `notebook_path` |

### O que `validacao` mede (e o que não mede)

O Copy REST→JSON sem mapping copia a resposta "como está". Os contadores do output medem **bytes** (`dataWritten`, `dataRead`) ou **documentos/linhas** (`rowsCopied`), conforme a documentação de monitoramento do Copy, que também diz que `rowsRead`/`rowsCopied` **não se aplicam** quando os arquivos são copiados como estão, sem parsear. Por isso:

- `exigir_resposta` garante apenas que houve resposta com volume mínimo na métrica escolhida. Ele **não** conta itens de negócio. Mínimo de itens, campos obrigatórios e contrato dos dados são regra do **notebook de staging**.
- A métrica escolhida precisa existir no output do Copy: `verificar_metrica_*` falha com `api_rest_metrica_indisponivel` se não existir (nunca lê uma propriedade ausente). O padrão do exemplo é `dataWritten`.
- Se `exigir_resposta` é `false`, o mínimo não é avaliado, mas a métrica ainda precisa existir.

## Como escolher a paginação

| `paginacao.tipo` | Use quando | Campos | Regra do conector gerada |
|---|---|---|---|
| `sem_paginacao` | Resposta única | nenhum | `SupportRFC5988: false` (evita seguir `Link` sem querer) |
| `link_header_rfc5988` | A API devolve `Link: <url>; rel="next"` | nenhum | `SupportRFC5988: true` + `MaxRequestNumber` |
| `next_link_corpo` | URL da próxima página num campo do corpo | `campo_proximo` (`$.paging.next`), `condicao_fim` (opcional) | `AbsoluteUrl: $.campo` [+ `EndCondition`] + `MaxRequestNumber` |
| `next_link_header` | URL da próxima página em outro cabeçalho | `header_proximo` | `AbsoluteUrl: Headers.<nome>` + `MaxRequestNumber` |
| `offset_limit` | `?offset=N&limit=M` | `offset_inicial`, `condicao_fim` (obrigatória); `{offset}` e `{limite}` na URL | `AbsoluteUrl.{offset}: RANGE:ini::itens_por_pagina` + `EndCondition` + `MaxRequestNumber` |
| `numero_pagina` | `?pagina=N` | `pagina_inicial`, `condicao_fim` (obrigatória); `{pagina}` na URL | `AbsoluteUrl.{pagina}: RANGE:ini::1` + `EndCondition` + `MaxRequestNumber` |
| `cursor` | Cursor opaco devolvido no corpo | `parametro_cursor`, `campo_cursor_corpo`, `condicao_fim` (opcional) | `QueryParameters.<param>: $.campo` [+ `EndCondition`] + `MaxRequestNumber` |

`condicao_fim` = `{caminho, operador}`, com `caminho` `$.campo` (corpo) ou `headers.nome` e `operador` `Empty`, `NonExist`, `Exist` ou `Const:<valor>`. Nos tipos em que é opcional (`next_link_corpo`, `cursor`) o objeto continua presente, com `caminho` e `operador` vazios, e nenhuma `EndCondition` é gerada. Em `offset_limit` e `numero_pagina` vazio falha em `validar_fim_*`. A documentação alerta que, quando o "next" repete a última URL, o processo gera requisições infinitas se não houver `EndCondition` ou `MaxRequestNumber`; por isso `max_requisicoes` é sempre aplicado.

Limitações do conector (documentação): paginação não é suportada quando o topo da resposta é um array JSON; só respostas JSON. Valores de config usados para montar as regras não podem ter aspas, barra invertida nem espaços (o schema restringe os padrões).

Acrescentei `link_header_rfc5988` à lista pedida porque o conector já trata `Link` por padrão e `AbsoluteUrl: Headers.Link` receberia o texto `<url>; rel="next"`, não uma URL.

## Limites, rate limit, 429 e truncamento

- `requestInterval` espaça as páginas **de um mesmo Copy**. Não coordena endpoints paralelos: N endpoints em paralelo contra a mesma API somam taxas. Dimensione `paralelismo.modo` pelo limite da API (comece em `sequencial` ou `paralelo_baixo`).
- Não há tratamento específico de HTTP 429/`Retry-After` no conector REST. Resposta 429 faz o Copy falhar e entra a política de retry da atividade (2 tentativas, 120 s). Se a API pedir `Retry-After` maior, aumente `retryIntervalInSeconds` do Copy ou o `intervalo_requisicoes`.
- **Timeout do Copy x pior caso.** O Copy tem timeout literal de 2 h. O pior caso teórico de um endpoint é `max_requisicoes × (timeout_requisicao + intervalo_requisicoes)`; se passar de 2 h, o Copy pode ser cancelado pelo timeout antes de `max_requisicoes`. O validador emite **aviso** (não erro) por endpoint do exemplo, porque o pior caso é um limite teórico: o tempo real é `páginas × (latência + intervalo)`. Ajuste `max_requisicoes` ao volume esperado ou o timeout do Copy no JSON.

### Truncamento por `max_requisicoes` (heurística, hipótese de QA)

`MaxRequestNumber` é trava, não critério de fim: se for atingida, o Copy termina **com sucesso e dados incompletos**. A documentação consultada (REST connector e monitoramento do Copy) **não lista** contagem de requisições ou páginas no output do Copy, então não há como medir isso com evidência documentada. O template implementa, por isso, uma verificação defensiva e **fail-closed**, nos tipos paginados:

1. `verificar_contagem_*`: se o output do Copy não tem `rowsCopied`, falha com `api_rest_truncamento_nao_verificavel`.
2. `verificar_truncamento_*`: falha com `api_rest_possivel_truncamento` se `rowsCopied >= max_requisicoes` (quando `limites.rowscopied_representa = paginas`) ou `>= max_requisicoes × itens_por_pagina` (quando `itens`).

Isso depende de duas hipóteses não verificadas: que `rowsCopied` exista no output do Copy REST→JSON sem mapping, e o que ele conta (documentos/páginas ou itens). A verificação pode falhar sempre (se `rowsCopied` não existir) ou dar falso positivo (se `rowscopied_representa` estiver errado). Ambos os casos aparecem como falha explícita, nunca como sucesso silencioso. **Bloqueio:** não usar em produção até QA confirmar o que o output realmente traz; se não houver uma métrica confiável, a decisão do time é trocar a verificação (por exemplo, checar no notebook de staging a presença do marcador de fim da última página) ou aceitar o risco com `max_requisicoes` folgado.

## Retry e idempotência

- Copy: `retry` 2, `retryIntervalInSeconds` 120, `timeout` 2 h (valores **literais** na atividade; ajuste no JSON se a API pedir outro perfil).
- O retry é seguro porque o caminho do arquivo é determinístico (ver abaixo): a nova tentativa reescreve o mesmo arquivo da mesma execução. Por isso POST só entra com `post_idempotente: true`.
- Notebook de staging: `retry` 0. Só habilite retry no notebook depois de garantir idempotência nele (MERGE/substituição seletiva), como em `adf-authoring/failure.md`.
- Lookup do config e leitura do segredo: retry 2 (leituras idempotentes).

## Landing, `run_id` e reprocessamento

```
01-landing/<landing.raiz>/<sistema>/<endpoint>/data_referencia=<yyyy-MM-dd>/run_id=<RunId do orquestrador>/<endpoint>_<RunId do orquestrador>_<RunId do filho>.json
```

- O `RunId` do orquestrador fica no caminho; o `RunId` do filho (`pipeline().RunId` do `pl_api_rest_endpoint`) entra também no **nome do arquivo**. Retry de atividade dentro do mesmo filho reescreve só o próprio arquivo (mesmo RunId do filho). Execuções diferentes têm `run_id` diferente e nunca se sobrescrevem; a landing continua imutável.
- "Rerun from failed activity" no ADF gera novo `RunId`: o novo arquivo fica em outro `run_id`, e o arquivo parcial da execução que falhou permanece na landing. O notebook de staging deve ler só o caminho que recebe por parâmetro, não varrer a pasta do endpoint.
- Parâmetros enviados ao notebook (nomes dos widgets): `run_id`, `run_id_endpoint`, `sistema`, `endpoint`, `container_landing`, `diretorio_landing`, `arquivo_landing`, `caminho_landing`, `janela_inicio`, `janela_fim`, `data_referencia`.

## Paralelismo e a limitação do `batchCount`

`batchCount` do ForEach é um inteiro literal no JSON. Em vez de tentar parametrizá-lo, o orquestrador tem **uma ForEach por perfil**, escolhida por um Switch sobre `paralelismo.modo`: `sequencial` (`isSequential: true`), `paralelo_baixo` (2), `paralelo_medio` (5), `paralelo_alto` (10). Para outro valor, edite o `batchCount` do caso correspondente (máximo 50 por documentação; limite de 100.000 itens). O perfil escolhido limita quantos endpoints (execuções do filho) rodam ao mesmo tempo; cada filho tem um Copy.

Falha de um endpoint não interrompe os demais, mas o ForEach termina como falha ao final; `ExecutePipeline` tem `waitOnCompletion: true`, então a falha chega ao orquestrador e ao trigger.

## Autenticação

- **Padrão (`ls_api_rest_anonimo`)**: o linked service é `Anonymous`, e a credencial vai em cabeçalho. Com `autenticacao.tipo = header_key_vault`, uma Web activity (identidade gerenciada da factory, `secureInput`/`secureOutput`) lê o segredo do Key Vault e um SetVariable seguro o guarda; o Copy o injeta em `additionalHeaders` (`secureInput` ligado). Cobre API key, bearer estático e Basic pré-montado (`cabecalho_prefixo` + segredo). O nome do cabeçalho e o valor são escapados (barra invertida e aspas) antes de montar o JSON do cabeçalho; o nome do cabeçalho e o segredo do cofre ainda são validados pelo schema (padrões) e pelo cofre.
- **Login por token (`token_login`)**: para APIs que exigem um POST de login (usuário, senha, client-id etc.) e devolvem um token. `token_login.url` é a URL absoluta do login (pode ser outro host); `corpo_modelo` é o JSON do corpo com placeholders `{nome}`; `segredos` lista `{placeholder, segredo_nome}` lidos do cofre `key_vault_url` (um ForEach sequencial, `secureOutput`); cada valor é escapado para string JSON antes de entrar no corpo. A resposta do login dá o token em `campo_token` (primeiro nível, ex.: `access_token`), que vai em `cabecalho_nome` com `cabecalho_prefixo`. O token não é renovado por refresh: cada lote de detalhe (`pl_api_rest_detalhe_lote`) faz login de novo, então dimensione `detalhe.tamanho_lote` para o lote terminar antes de o token vencer. O bloco de credencial é idêntico no endpoint e no lote (o validador confere).
- A URL do cofre só é aceita se começar com `https://`, terminar em `.vault.azure.net` e não tiver caminho (`validar_endpoint`).
- O factory precisa de permissão de leitura de segredos no cofre (papel Key Vault Secrets User ou policy Get). Token válido não prova essa permissão.
- **OAuth2 client credential e identidade gerenciada**: a documentação lista esses modos como `authenticationType` do linked service. Não encontrei confirmação de que o tipo de autenticação possa ser parâmetro, então há um linked service e um dataset por modo (`*_oauth2`, `*_msi`). Para adotar: copie `pl_api_rest_endpoint`, troque `ds_api_rest_anonimo` pelo dataset da variante nos Copy (e passe os parâmetros extras do dataset) e remova `obter_credencial`/cabeçalho.
- API em rede privada: use `connectVia` (SHIR) no linked service REST; o template não fixa IR.
- Segredos nunca em literal: o validador reprova `SecureString` e strings com padrão de segredo. As variantes OAuth2 usam `AzureKeyVaultSecret` com `KV_DataFactory_tk`; o token do Databricks fica no linked service existente `Databricks_TKE`.

## Detalhe por id (lista → detalhe)

Muitas APIs entregam uma lista de ids numa chamada e o registro completo em outra (`/{id}/...`). Com `detalhe.ativo = true`, depois do Copy do endpoint:

1. `pl_api_rest_detalhe` lê **o arquivo que acabou de ser gravado na landing** (Lookup em `ADLS_JSON`), então o detalhe usa exatamente a lista guardada (landing imutável, reexecução reproduzível).
2. `caminho_lista` vazio: a resposta é um array de itens (o Lookup devolve no máximo 5000 linhas; atingir 5000 **falha**, para não perder ids em silêncio). Com `caminho_lista`, a resposta é um objeto e o array fica nesse campo de primeiro nível (limite de 4 MB do Lookup).
3. Mais ids que `detalhe.max_itens` falha a execução (proteção contra janela grande demais).
4. Os ids são divididos em lotes de `tamanho_lote` (sequenciais). Cada lote obtém credencial/token próprio e busca `detalhe.base_url` (vazio = `base_url`) + `caminho_relativo` com `{id}` = `item()[campo_id]` codificado, com o paralelismo de `detalhe.paralelismo` (mesmos perfis 2/5/10).
5. Cada resposta vira um arquivo `<endpoint>_<id>.json` em `<diretório do endpoint>/detalhe/lote=N/`. O notebook de staging recebe `diretorio_detalhe`.
6. Falha de um id (após retry 2) falha o lote, o endpoint e a execução, com lote e id na mensagem. Diferente de cargas legadas que guardam uma lista de falhas e seguem: aqui a reexecução é o caminho, com novo `run_id`.

## Falha propagada

- Nenhum caminho termina só em Upon Failure: cada `falha_*` é uma Fail activity (mensagem com etapa, sistema, endpoint e `RunId`, sem dado nem URL com parâmetros).
- Falhas de negócio: config inválida, tipo/método/autenticação desconhecido, POST sem `post_idempotente`, URL de cofre fora do padrão, placeholder de janela sem valor, nenhum endpoint selecionado, modo de paralelismo desconhecido, métrica ausente, resposta abaixo do mínimo, truncamento possível ou não verificável.
- Switches têm default que termina em Fail.

## Como adotar numa nova API (passo a passo)

1. Crie/identifique o RD020 da demanda e confirme com o time dono da API: autenticação, limite de taxa, paginação, campo de janela incremental.
2. Faça uma cópia da pipeline `pl_api_rest_orquestrador` com o nome da carga (sem renomear o filho). O nome da pipeline é o nome do config.
3. Escreva `05-system/pipeline_config/<nome da pipeline>.json` a partir de `config/exemplo_config_api.json` e valide contra `config/schema_config_api.json`.
4. Crie o segredo no Key Vault (o config guarda só nome e URL do cofre) e garanta o acesso da identidade da factory.
5. Em QA, troque `ADLS_JSON` por `ADLS_JSON_QA` conforme a seção "Recursos que já existem no factory". Confirme que o factory tem permissão de dados nas contas e que `Databricks_TKE` serve para a carga.
6. Escreva o notebook de staging (ele recebe os parâmetros listados acima; mínimo por item é regra dele) e informe o `notebook_path` no endpoint.
7. Se a API tiver login por token ou lista → detalhe, preencha `autenticacao.token_login` e `detalhe` (ver `config/pl_teste_api_rest_esales_propostas.json`).
8. Rode `python tests/validar_template.py` (nesta pasta) e, em QA, teste um endpoint de cada tipo de paginação com `endpoints_filtro` e janela curta, incluindo um caso que atinja `max_requisicoes` de propósito para observar a verificação de truncamento. Registre contagens agregadas (sem dados) como evidência.
9. Abra o PR com retrato anterior, mudança e impacto; a publicação segue CAB e é manual.

## Validação

`python tests/validar_template.py` roda a **validação estrutural** (somente stdlib; usa `jsonschema` se instalado): confere a forma dos arquivos, **não** o comportamento em runtime. Verifica: JSON, nomes, referências e parâmetros entre pipeline/dataset/linkedService, expressões balanceadas e referências a atividades/variáveis/parâmetros, policy e timeout explícitos, `waitOnCompletion`, `batchCount` literal, Switch com default Fail, caminhos Upon Failure terminando em Fail, ausência de segredo, configs de exemplo e de teste contra o schema e contra as regras de `validar_endpoint`, bloco de credencial/token idêntico no endpoint e no lote com variáveis de segredo seguras, consistência entre schema e pipelines, **campos lidos por expressão obrigatórios no schema** e variáveis com default, layout `adf/` (só artefatos novos, sem placeholder `<...>`, folder `Templates/API REST`, referências aos recursos existentes com os parâmetros certos), regras de `validar_endpoint` (cofre, POST, placeholders), `EndCondition`/`MaxRequestNumber` por caso, presença das verificações de métrica/mínimo/truncamento, `{limite}` e **aviso** de timeout do Copy.

`python tests/validar_template.py --autoteste` aplica mutações no template (campo opcional, variável sem default, cursor sem EndCondition, cofre/POST sem regra, offset sem `condicao_fim`, falta de `{limite}`, falta da verificação de truncamento, segredo literal, caminho Upon Failure sem Fail, placeholder em artefato do ADF, pipeline sem folder, recurso existente entregue por engano, parâmetro errado para `ADLS_JSON`, referência desconhecida, `token_login` sem segredos, placeholder do login fora do corpo, detalhe sem `{id}`, bloco de token divergente, token sem `secureOutput`, `validar_endpoint` sem `token_login`) e exige que cada uma seja reprovada.

## Habilidades e fontes

Habilidades carregadas: `ilia:adf-authoring`, `ilia:ilia-engenharia-tke`. Contexto TKE lido: guia-resumo, ADF só ingestão, conjuntos de dados parametrizados, padrões de carga incremental. Documentação Microsoft Learn consultada em 13/11/2026:

- [Copy data from and to a REST endpoint](https://learn.microsoft.com/en-us/azure/data-factory/connector-rest): propriedades de `RestSource`, `paginationRules`, `requestInterval`, `httpRequestTimeout`, autenticação do `RestService`, exportar JSON como está.
- [Monitor copy activity](https://learn.microsoft.com/en-us/azure/data-factory/copy-activity-monitoring): propriedades do output (`dataRead`, `dataWritten`, `rowsCopied` etc.); sem contagem de requisições/páginas; `rowsRead`/`rowsCopied` não se aplicam a cópia como está, sem parsear; só as propriedades aplicáveis aparecem.
- [Expressões e funções](https://learn.microsoft.com/en-us/azure/data-factory/control-flow-expression-language-functions): `contains` em dicionário por chave, `coalesce` só para null; a página não documenta operador null-safe nem se `if` avalia os dois ramos.
- [Pipelines e atividades](https://learn.microsoft.com/en-us/azure/data-factory/concepts-pipelines-activities): policy só em atividades de execução; limite flexível de 120 atividades; sem regra de aninhamento de If/Switch.
- [Parameterize linked services](https://learn.microsoft.com/en-us/azure/data-factory/parameterize-linked-services): Generic REST com parametrização nativa.
- [JSON format](https://learn.microsoft.com/en-us/azure/data-factory/format-json): `JsonSink`, `filePattern`, dataset `Json`.
- [ForEach activity](https://learn.microsoft.com/en-us/azure/data-factory/control-flow-for-each-activity): `batchCount` (padrão 20, máximo 50) e limites.
- [Web activity](https://learn.microsoft.com/en-us/azure/data-factory/control-flow-web-activity): autenticação MSI, `httpRequestTimeout` (máximo 10 min), `datasets`/`linkedServices` obrigatórios.

## Pendências, hipóteses de QA e bloqueio de produção

Decisões em aberto (precisam de dono):

1. **Controle de watermark para APIs**: o template só injeta `janela_inicio`/`janela_fim` recebidos por parâmetro. Quem calcula a janela (trigger tumbling window, tabela de controle, notebook) e quando avança o watermark (só após sucesso) não foi definido; não foi inventado.
2. **Verificação de truncamento**: depende das hipóteses abaixo; é **bloqueio de uso em produção** até QA.
3. **Variantes OAuth2/MSI**: manter como cópia do filho ou generalizar, conforme demanda.
4. Confirmar que `Databricks_TKE` é o linked service/cluster adequado para novas cargas e que `ADLS_JSON` aceita o `Folder`/`File` determinísticos do template (os parâmetros vieram dos metadados do repo, não de execução).
5. Perfis de paralelismo (2/5/10) e valores de retry/timeout são padrões do template, não decisão do time.

Hipóteses de QA (não verificadas em ambiente; nenhuma execução foi feita). Resultados esperados e como o template reage:

- **Output do Copy REST→JSON sem mapping**: se `rowsCopied` e `dataWritten` existem e o que contam (documentos/páginas ou itens). Reação: `verificar_metrica_*` e `verificar_contagem_*` falham de forma explícita se a propriedade não existir; `rowscopied_representa` pode gerar falso positivo.
- **Parada do cursor**: a expectativa é que o conector pare quando o campo de cursor vem nulo/ausente (a documentação diz que para quando qualquer JSONPath de `paginationRules` retorna null, mas não foi testado para `cursor`). Use `condicao_fim` e `max_requisicoes` como proteção.
- `paginationRules` e `additionalHeaders` recebidos como **expressão de objeto** (`@json(concat(...))`, `@union(...)`), usados em `next_link_corpo`, `offset_limit`, `numero_pagina`, `cursor` e no cabeçalho de autenticação, porque as chaves dependem do config. A documentação mostra o objeto estático; a aceitação de expressão nesses campos precisa de teste (plano B: um Copy por combinação com chaves fixas, ou geração do JSON pelo CI).
- Chave `SupportRFC5988`: a tabela de chaves usa `SupportRFC5988`, e a dica usa `supportRFC5988` (a documentação diz que as chaves diferenciam maiúsculas e minúsculas).
- `requestBody` nulo em GET (`if(..., null)`).
- Se o Copy sem mapping grava todas as páginas num único arquivo e preserva o corpo como a API entregou (envelopes incluídos).
- Web activity com MSI no recurso `https://vault.azure.net` (a página consultada só exemplifica `management.azure.com`) e formato da resposta (`.value`) da leitura de segredo do Key Vault.
- Aninhamento: o ADF Studio recusou IfCondition dentro de Switch (confirmado no branch de teste em 13/11/2026); o validador agora reprova If/Switch dentro de If/Switch e ForEach/Until dentro de ForEach/Until. ForEach dentro de Switch também foi recusado (13/11/2026): os modos de paralelismo viraram ForEach de nível superior com a lista filtrada pelo modo.
- `union()` de objetos com chave repetida mantém o último valor (sentinela -1 das verificações).
- `policy.retry` e `timeout` literais: parametrizá-los por expressão não foi confirmado.
- `token_login`: Web activity POST com `body` string vinda de variável e `Content-Type: application/json`; acesso à saída do login por chave dinâmica (`output[campo_token]`).
- Detalhe: Lookup JSON sobre o arquivo gravado pelo Copy (array de primeiro nível → linhas); `first(...)?[campo]` com chave dinâmica quando `caminho_lista` é preenchido; ForEach dentro de Switch no lote.
- Permissões (Key Vault, ADLS, Databricks), IR e rede da API.
