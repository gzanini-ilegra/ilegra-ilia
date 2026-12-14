# Unity Catalog para novos desenvolvimentos — Plataforma de Dados TKE

Inventário do metastore Hive atual do `DataBricks-TKE` e padrão proposto para que **os novos desenvolvimentos** nasçam num catálogo Unity Catalog, mantendo o Synapse serverless como camada de consumo.

> **Escopo.** Este documento não é um plano de migração do que já existe. As tabelas atuais continuam no Hive. A ordem por domínio da seção 6 é uma sugestão para uma migração futura, que terá demanda própria.

## 1. Objetivo

- Mostrar o ponto de partida: esquemas, tipos de tabela, mounts, locations e permissões do Hive.
- Definir como criar o novo catálogo e recriar os schemas no Unity Catalog, seguindo o padrão do guia (seção 5): `tke_prd` e `tke_qa`, schemas `<camada>_<area>`.
- Escolher como o Synapse vai ler as tabelas novas, já que **o Synapse serverless não lê tabelas managed do Unity Catalog**.

## 2. Hive metastore hoje

| Item | Valor |
|---|---|
| Esquemas | 86 (4 vazios: `concur`, `las_curated`, `las_external`, `las_staging`) |
| Tabelas | 1105: **985 external** e **120 managed**; nenhuma view |
| Formato | 100% Delta |

### Tabelas por esquema

| Esquema | Total | Managed | External |
|---|---|---|---|
| et | 298 | 0 | 298 |
| esales / esales_qa | 43 / 63 | 2 / 0 | 41 / 63 |
| dise / dise_qa / diseqa | 58 / 11 / 1 | 7 / 0 / 0 | 51 / 11 / 1 |
| divn / divn_qa | 44 / 15 | 0 / 0 | 44 / 15 |
| finrpts / finrpts_qa | 43 / 16 | 24 / 7 | 19 / 9 |
| osh / osh_qa | 32 / 37 | 1 / 0 | 31 / 37 |
| iris_qa | 32 | 21 | 11 |
| dimd / dimd_qa | 29 / 13 | 6 / 7 | 23 / 6 |
| dls_qa | 22 | 0 | 22 |
| dlog / dlog_qa | 21 / 2 | 1 / 0 | 20 / 2 |
| eox / eox_qa / eoxteste | 18 / 14 / 2 | 6 / 2 / 2 | 12 / 12 / 0 |
| bi | 18 | 1 | 17 |
| las / las_governance / las_landing | 14 / 1 / 1 | 0 / 1 / 0 | 14 / 0 / 1 |
| datamonitor / datamonitor_qa | 14 / 1 | 1 / 0 | 13 / 1 |
| rpa / rpa_qa | 12 / 14 | 2 / 0 | 10 / 14 |
| ajur / ajur_qa | 12 / 4 | 4 / 0 | 8 / 4 |
| opx / opx_qa | 12 / 7 | 0 / 0 | 12 / 7 |
| default | 10 | 7 | 3 |
| dpcp / dpcpqa | 6 / 9 | 0 / 0 | 6 / 9 |
| geor, painelglobalsla | 9 cada | 0 | 9 cada |
| lean / lean_qa | 9 / 1 | 0 | 9 / 1 |
| base | 8 | 0 | 8 |
| esales_bi | 6 | 0 | 6 |
| facilities / facilitiesqa | 6 / 3 | 2 / 0 | 4 / 3 |
| field_qa, genoa | 6 cada | 1 / 0 | 5 / 6 |
| ait / ait_qa | 5 / 6 | 0 | 5 / 6 |
| abbiamo / abbiamo_qa | 5 / 3 | 5 / 3 | 0 |
| aevo / aevo_qa, elevate / elevate_qa | 5 / 1, 5 / 3 | 0 | todas |
| sic | 5 | 0 | 5 |
| sap | 4 | 0 | 4 |
| esales_db / esales_db_qa | 3 / 3 | 2 / 2 | 1 / 1 |
| cscfisc, cscplan, nps, dipe, lemontech_qa, devops_qa | 3 cada | 0 | todas |
| audit / audit_qa, touchless / touchless_qa | 2 / 2 | 0 | todas |
| csccosp / csccosp_qa, dcom / dcom_qa, inflation / inflation_qa | 2 / 1, 1 / 2, 1 / 2 | 0 | todas |
| curated, systemconfig | 2 cada | 0 / 2 | 2 / 0 |
| frotas, gpi, greatexpectations, mkt, pdc, staging | 1 cada | 0 (staging: 1) | 1 (staging: 0) |

### Mounts e locations

Existem 24 pontos de montagem em `dbfs:/mnt`: `01-curated`, `01-landing`, `01-landing-qa`, `02-landing-qa`, `02-staging`, `02-staging-qa`, `03-cuarated-qa`, `03-curated`, `03-curated-qa`, `03-curatedBI`, `03-landing`, `04-analytics`, `05-system`, `05-system-qa`, `06-checkpoint`, `06-checkpoint-qa`, `07-schema`, `07-schema-qa`, `adf-configs`, `esales`, `lake`, `osh`, `poc-iris-cdc`, `{path_curated}`.

Todas as tabelas apontam para um mount ou para o DBFS root; nenhuma usa `abfss://` direto.

| Location | Tabelas |
|---|---|
| `/mnt/03-curated` | 434 |
| `/mnt/03-curated-qa` | 303 |
| `/mnt/lake` | 299 (298 do `et`) |
| `dbfs:/user/hive/warehouse` (DBFS root) | 42 |
| `/mnt/osh` | 13 |
| `/mnt/04-analytics` | 6 |
| `/mnt/01-landing`, `/mnt/05-system` | 2 cada |
| `/mnt/01-landing-qa`, `/mnt/02-staging`, `/mnt/poc-iris-cdc`, `dbfs:/dbfs` | 1 cada |
### Permissões

- Os grants estão no catálogo `hive_metastore` e são herdados por todos os esquemas, para um usuário individual com acesso total (`OWN`, `USAGE`, `SELECT`, `MODIFY`, `CREATE`, `READ_METADATA`).
- O principal `vortigo` tem acesso negado (`DENIED_*`) em todos os esquemas.
- Os donos dos esquemas são usuários individuais. Algumas tabelas pertencem a `root` ou a usuários que já não existem.
- Não há grupos de leitura ou escrita: o acesso depende de pessoas, não de papéis.

### Unity Catalog hoje

O metastore Unity Catalog já está atribuído ao workspace, mas o catálogo padrão ainda é `hive_metastore`. Existe apenas o catálogo de POC `poc_ilegra_vortigo`, com uma storage credential e uma external location em `datalakeqa01`. Não há external location em `datalakeproduction01`.

## 3. Managed ou external: o que muda

| Aspecto | External | Managed |
|---|---|---|
| Onde ficam os arquivos | No caminho que a carga define (`abfss://03-curated@…/<area>/<assunto>`) | No local que o Unity Catalog escolhe dentro do *managed storage* do catálogo ou schema, numa pasta com ID |
| `DROP TABLE` | Remove só o registro; os arquivos continuam no lake | Remove o registro e os arquivos (no Unity Catalog, recuperável por `UNDROP` por 7 dias) |
| Quem lê os arquivos | Qualquer leitor com permissão no storage; o **Synapse lê a mesma pasta Delta** | Só pelo Databricks e pelo Unity Catalog. O acesso direto ao caminho é bloqueado, então **o Synapse não lê** |
| Recursos automáticos | Otimizações são manuais (`OPTIMIZE`, `VACUUM`, propriedades da tabela) | Otimização preditiva, compactação e estatísticas automáticas, *liquid clustering* |
| Compatibilidade com o Synapse | É preciso garantir reader 1 / writer 2, sem deletion vectors e sem row tracking | Recursos novos (deletion vectors, row tracking) vêm ligados por padrão e quebrariam a leitura mesmo com acesso ao caminho |
| Governança do caminho | Exige external location e permissão `CREATE EXTERNAL TABLE` | O Unity Catalog cuida do caminho; só os grants da tabela importam |

Atenção ao Hive de hoje: as 120 tabelas managed, inclusive as que estão em locations de mount, apagam os dados num `DROP`, e ali não existe `UNDROP`.

## 4. Fundação do novo catálogo

1. **Access Connector for Azure Databricks**: uma identidade gerenciada por ambiente, com `Storage Blob Data Contributor` só nos contêineres das camadas de `datalakeqa01` e `datalakeproduction01`. Sobre ela, uma **storage credential** no Unity Catalog. Nenhum segredo ou chave de conta.
2. **External locations** por conta e camada, em `abfss://` (sem mount): `01-landing` (leitura), `02-staging` e `03-curated` (leitura e escrita), com o mesmo path relativo em QA e Prod.
3. **Catálogos** `tke_qa` e `tke_prd`. O *managed storage* de cada um fica numa pasta ou contêiner dedicado, **fora de `03-curated`**: o Unity Catalog não permite sobrepor o storage managed ao caminho de tabelas external.
4. **Schemas** `<camada>_<area>`, recriados no Unity Catalog conforme a área ganha desenvolvimento novo (`staging_dise`, `curated_dise`…), sem copiar os esquemas do Hive.
5. **Grants a grupos**, com o grupo como dono: engenharia (escrita em `staging_*` e `curated_*`), identidade de execução do ADF e do cluster, e leitura de BI. Nenhum grant individual.
6. **Cluster em modo de acesso Unity Catalog** (dedicado ou standard) para os notebooks novos, que usam o nome de três partes (`tke_prd.curated_dise.<tabela>`) e caminhos `abfss://`. Mounts não são usados em desenvolvimento novo.
7. **Synapse**: a identidade que consulta (identidade do workspace ou usuário do Entra) recebe `Storage Blob Data Reader` em `03-curated`.

O método de criação do catálogo é validado em QA antes do primeiro uso em Prod (guia, seção 5).

## 5. Métodos de disponibilização para o Synapse

### Método A — tabela external Delta em `03-curated`

```
notebook (UC) ──> tke_prd.curated_<area>.<tabela>  EXTERNAL, Delta
                       │ LOCATION abfss://03-curated@datalakeproduction01.dfs.core.windows.net/<area>/<assunto>
                       ▼
Synapse serverless: VIEW … OPENROWSET(BULK '<area>/<assunto>/', DATA_SOURCE = 'curated', FORMAT = 'DELTA')
```

- A tabela é criada com `LOCATION` dentro da external location de `03-curated`, e o Synapse lê os mesmos arquivos. Não há cópia nem passo extra.
- Na criação, a tabela é fixada para o leitor do Synapse: `delta.enableDeletionVectors = false`, `delta.enableRowTracking = false`, reader 1 / writer 2, sem *column mapping*. Isso evita que um runtime novo ligue esses recursos sozinho.
- No serverless, a leitura de Delta é por **view com `OPENROWSET … FORMAT = 'DELTA'`** na pasta raiz da tabela. Tabela externa sobre pasta Delta não é suportada, e ler os Parquet internos como Parquet comum ignora updates e deletes.
- Prós: um só dado e um só passo; o curated é a fonte do consumo. Contras: abre mão dos recursos managed e depende do teste de compatibilidade em QA (guia, seção 5).

### Método B — tabela managed com materialização em `03-curated`

```
notebook (UC) ──> tke_prd.curated_<area>.<tabela>  MANAGED (managed storage do catálogo)
      │ passo de publicação no mesmo notebook, depois da qualidade
      ▼
abfss://03-curated@…/<area>/<assunto>/  Parquet (snapshot) ou Delta compatível
      ▼
Synapse serverless: external table (Parquet) ou view OPENROWSET (Delta)
```

- Sim, a materialização pode ser no lake, em `03-curated`. A identidade do Access Connector tem escrita pela external location, e a pasta publicada é um caminho próprio, fora do managed storage do catálogo.
- Formato do publicado:
  - **Parquet**: uma pasta de snapshot por publicação, trocada só depois de completa, para o Synapse nunca ler uma escrita pela metade.
  - **Delta** compatível (reader 1 / writer 2, sem deletion vectors): sobrescreve no lugar, e o log transacional garante a leitura consistente.
- Prós: a tabela de trabalho usa todos os recursos managed, e o contrato do Synapse fica desacoplado dela (colunas e tipos publicados mudam só por decisão). Contras: um passo a mais em cada carga, o dado duplicado no storage e um atraso entre a tabela e o publicado. Se o passo falhar, o Synapse continua com a última publicação válida, e o ADF fica em falha.

### Recomendação

| Camada | Tipo de tabela | Por quê |
|---|---|---|
| `staging_<area>` | **Managed** | Sem consumidor externo; aproveita otimização, `UNDROP` e governança sem cuidar de caminho |
| `curated_<area>` | **External Delta (Método A)** | O Synapse lê direto, sem passo extra |
| `curated_<area>` com recurso incompatível com o Synapse ou contrato a isolar | **Managed + materialização (Método B)** | Quando o Método A não serve |

Validar em QA, com uma tabela piloto: criação do catálogo, external location, propriedades Delta, leitura pela view no Synapse com a identidade real de consumo, e reconciliação de contagens. O resultado entra no RD020 da demanda piloto.

## 6. Ordem por domínio

A partir da aprovação do padrão, **toda demanda nova de uma área grava no catálogo Unity Catalog** e cria o schema da área (`staging_<area>` e `curated_<area>`) na primeira vez. O legado da mesma área continua no Hive.

Sugestão para a primeira demanda: uma área pequena e com QA e Prod bem separados (`touchless`, `audit` ou `inflation`), para validar a fundação com baixo risco.

Para uma **migração futura** do legado (fora deste escopo), a ordem sugerida, do menor para o maior risco:

| Onda | Domínios | Critério |
|---|---|---|
| 1 | `touchless`, `audit`, `inflation`, `aevo`, `ait`, `elevate`, `lean`, `nps`, `opx`, `sic`, `geor`, `genoa`, `painelglobalsla`, `sap`, `csc*`, `base` | Poucas tabelas, só external em `03-curated` |
| 2 | `divn`, `dlog`, `dimd`, `esales` (+ `esales_bi`), `eox`, `bi`, `ajur`, `facilities` | Mais volume, algumas managed, mais consumidores de dados |
| 3 | `dise`, `osh`, `finrpts`, `rpa`, `dpcp`, `abbiamo` | QA e Prod no mesmo esquema, mount próprio ou muitas managed |
| 4 | `et`, `iris_qa`, `default`, `staging`, `curated`, `las_*`, `esales_db`, `systemconfig`, `datamonitor` | DBFS root, locations fora do padrão de camadas, esquemas técnicos |
