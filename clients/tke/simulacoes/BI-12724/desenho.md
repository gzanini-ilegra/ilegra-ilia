# Desenho da carga: BI-12724 PecaProduto

Fluxo do guia TKE (landing → staging → curated) no `datalakeqa01`. Cada camada já é um container (`01-landing`, `02-staging`, `03-curated`, `05-system`); a simulação usa só a pasta `ilia/` dentro de cada um.

| Passo | Onde | O que faz |
|---|---|---|
| 1. Lookup watermark | ADF `ilia_esales_PecaProduto` | Lê `05-system/ilia/watermark/esales_pecaproduto.json`; sem arquivo = carga Full |
| 2. Copy | ADF, origem `SQL_Server_ESALES_QA` | `SELECT * FROM dbo.pecaproduto WHERE COALESCE(dataAtualizacao, dataCriacaoObjeto) >= @watermark` (Full: sem WHERE). Grava Parquet em `01-landing/ilia/esales/pecaproduto/run_id=<RunId>/` |
| 3. Notebook staging | `/Users/<você>/ilia/ilia_esales_pecaproduto_staging` | Valida colunas e chave, deduplica no lote, grava Delta em `02-staging` (partição por `_run_id`, regravável) |
| 4. Notebook curated | `/Users/<você>/ilia/ilia_esales_pecaproduto_curated` | MERGE pela chave (insere novos, atualiza alterados, não regride), checa duplicidade e só então avança o watermark |

## Decisões

- **Watermark** = `COALESCE(dataAtualizacao, dataCriacaoObjeto)` (lacuna 6). Usa `>` estrito; risco de perder registros gravados no mesmo instante do watermark. Alternativa segura: `>=` e deixar o MERGE absorver a repetição. **Adotado: `>=`**, porque o MERGE é idempotente.
- **Idempotência:** reexecutar o mesmo `run_id` regrava só a partição desse lote em staging; o MERGE não regride versões mais novas; o watermark só avança depois do MERGE.
- **Agenda 01:00:** documentada, sem trigger criado (lacuna 7).
- **Exclusões na origem:** não tratadas (lacuna 5).
- **Chave:** `id` (PK da origem), passada no parâmetro `chave` dos notebooks.
- **Exclusão lógica:** a coluna `deleted` vai como campo; o consumo filtra `deleted = 0`.

## Estado

| Artefato | Estado |
|---|---|
| Notebooks (`databricks/`) | escritos, ainda não importados no workspace |
| Pipeline de carga no ADF | depende do schema e dos datasets ADLS a reutilizar |
| `ilia_PecaProduto_schema` | rodado em debug em 08/11, schema registrado em lacunas.md |

## Reaproveitamento verificado (somente leitura, 08/11/2026)

- `ADLS_Parquet` e `ADLS_JSON` usam o linked service `Data_Lake`, que aponta para **`datalakeproduction01`**. Não servem para a simulação.
- `ADLS_JSON_QA` usa o `QA_Data_Lake` (`datalakeqa01`) e pode ser reaproveitado para o watermark. **Não existe Parquet para QA**, então será criado um dataset novo `ilia_ds_qa_parquet` sobre o `QA_Data_Lake`. Pela direção de datasets parametrizados por origem, essa é uma lacuna do ambiente.
- Para executar notebooks, o ADF tem o linked service `Databricks_TKE`, com o cluster existente `0610-173735-stony885`, que é **compartilhado**. Usá-lo exige autorização explícita.

## Execução preparada (08/11/2026)

- **Lake:** a conta da pessoa não tem papel de dados no `datalakeqa01` (só de gerenciamento). Por isso as pastas `ilia/` não foram pré-criadas: elas surgem na primeira gravação do ADF e do cluster. A chave da conta não foi usada.
- **Databricks:** notebooks importados em `/Users/gabriel.zanini@ilegra.com/ilia/` (pasta nova, sem sobrescrever nada).
- **ADF:** arquivos em `adf/`, prontos para o branch `ilia`.
- **Riscos para a execução:**
  - O ADF executa com a identidade do linked service `Databricks_TKE`, que pode não ter leitura na pasta pessoal; nesse caso o notebook falha com "not found/permission".
  - O cluster `0610-173735-stony885` precisa ter acesso `abfss` ao `datalakeqa01`. Hoje o acesso conhecido é por mounts, e o mapeamento não está documentado.

## Antes de rodar (08/11/2026 18:2x)

- Branch `ilia` do ADF: commit `03ea921`, que adiciona `ilia_esales_PecaProduto` e `ilia_ds_qa_parquet`. Sem publish.
- Cluster `0610-173735-stony885` (`dbcluster`): **RUNNING**, modo USER_ISOLATION, autoscale de 1 a 2 workers, autotermination de 30 min. Já tem configuração de acesso ao `datalakeqa01` por chave de conta no `spark_conf`, então o `abfss` dos notebooks deve funcionar.
- A autenticação do `Databricks_TKE` não aparece no GET (credencial protegida). Continua o risco de a identidade dele não ler a pasta pessoal.

## Carga Full em debug (08/11/2026 ~18:26, ADF run `eaebf3d3-8e89-4b53-ac11-5ce69515aba8`)

| Atividade | Resultado |
|---|---|
| Existe watermark / Se houver watermark | sem watermark, carga Full |
| Copiar para landing | 650.507 lidas = 650.507 copiadas, 1 arquivo, 50,6 MB Parquet, 24 s, 4 DIU, sem erros |
| Staging | landing 650.507 = staging 650.507, 46 s |
| Curated | lote 650.507, MERGE sem chave duplicada, watermark `2026-11-06 14:05:06`, 46 s |

Critérios do ticket cobertos: a Full contempla todos os registros da origem em QA (contagem igual de ponta a ponta) e não há duplicidade de `id` em curated. O risco de permissão na pasta pessoal **não se materializou**: o ADF leu os notebooks.

### Evidência dos notebooks (exportação HTML dos runs Databricks)

- Parâmetros recebidos do ADF: `run_id=eaebf3d3-…`, `conta=datalakeqa01`, `chave=id`.
- Staging: leitura e validação em 3,8 s, gravação Delta em 10,5 s. Curated: MERGE em 9,9 s, checagem e watermark em 4,6 s.
- Tipos preservados do SQL até o Delta: `custo` decimal(14,3); `custoJSPV`, `custoeSales` e `diferencaCustoESalesSap` decimal(19,2); datas como timestamp; `versao` e `version` como long. **O risco de arredondamento dos `numeric` não se confirmou.**

## Carga incremental / reexecução (08/11/2026 ~18:31, ADF run `0cda73a2-64a3-4529-9dd3-91da3fed41c4`)

| Atividade | Resultado |
|---|---|
| Watermark | existia: `2026-11-06 14:05:06` |
| Copiar para landing | 1 lida = 1 copiada (só o registro com data `>=` watermark), 12 s |
| Staging | landing 1 = staging 1 |
| Curated | lote 1, MERGE sem duplicar `id`, watermark mantido em `2026-11-06 14:05:06` |

Critérios cobertos: o incremental captura só o que é `>=` watermark; o watermark avança corretamente e não regride; reexecutar não duplica nada (idempotência).
Critérios **não cobertos por regra da simulação** (exigiriam alterar a origem): inclusão real via `dataCriacaoObjeto`, alteração real via `dataAtualizacao`, agenda diária às 01:00 (trigger não criado) e consistência com o Dataflow E-SALES (consumo a jusante fora do escopo).
