# Padrões de carga incremental (aprendidos na BI-12724)

Estado: **evidência técnica + proposta**. Origem: comparação, em 08/11/2026, entre a carga `E-SALES DB` (entrega original da BI-12724, PR 1146, run de 08/11 01:00) e a simulação ILIA da mesma demanda (`clients/tke/simulacoes/BI-12724/`). As regras abaixo ainda **não foram aprovadas pelo time**. Onde divergem do Guia TKE v1.0, a divergência está marcada.

## O que já existe no ambiente (evidência)

A carga `E-SALES DB` (pasta CDC no ADF) é o padrão de CDC por banco mais recente encontrado:

| Peça | Como é feito |
|---|---|
| Config | `05-system/pipeline_config/<nome da pipeline>.json` (lido pelo `ADLS_JSON`): `source_config.watermark_table`, `sink_config.landing` (container, diretório e arquivo com `{schema}`, `{table}`, `{date}`, `{timestamp}`), `notebook_config.bronze/silver` |
| Controle | tabela Delta de watermark (uma linha por `table_schema`, `table_name`, `watermark_column`), lida pelo ADF via `AzureDatabricksDeltaLake` (`ADDL_dbcluster`) |
| Janela | `> watermark AND <= início da execução` (parâmetro `timestamp` no fuso `E. South America Standard Time`, formato `yyyy-MM-dd HH:mm:ss.fff`); a Full usa `1900-01-01` |
| Pré-checagem | `COUNT(*)` na janela; só copia e processa se houver registro |
| Fluxo | ForEach por tabela → Copy para landing em Parquet → notebook bronze **genérico** → notebook silver **por tabela** |
| Silver | lê a bronze com Structured Streaming `trigger(availableNow=True)` e checkpoint em `06-checkpoint/...`; `foreachBatch` com MERGE |
| Desempate | `event_ts` (UTC) e depois `_landing_ingested_at`; o MERGE só atualiza se a versão for mais nova |
| Fuso | `event_ts` = `to_utc_timestamp(..., "America/Sao_Paulo")` e `event_ts_local` |
| Tabela | registrada no metastore (`ESALES_DB.silver_dbo_pecaproduto`), caminho externo em `03-curated`, `delta.enableDeletionVectors = false` |
| Agenda | trigger diário com o parâmetro `timestamp` calculado no fuso local |

## Checklist para novas cargas incrementais

Use antes de escrever o pipeline e os notebooks. Cada item tem a origem que o justifica.

1. **Chave = PK `NOT NULL` da origem.** Confirme no `INFORMATION_SCHEMA`/`sys.indexes`. Não use coluna anulável (no original, `uuid` é anulável: nulos se fundem no `row_number` e nunca casam no MERGE). *Origem: schema de `dbo.pecaproduto`; habilidade `databricks-pyspark-batch` (Delta: chave estável e nulos).*
2. **O watermark cobre criação e alteração.** Se o requisito cita uma data de criação e uma de atualização, use `COALESCE(atualizacao, criacao)` ou duas condições. Uma coluna anulável sozinha perde os registros novos. *Origem: ticket BI-12724 × `watermark_column = dataAtualizacao` no original.*
3. **Janela com limite superior** (`> wm AND <= início da execução`) e watermark gravado só depois do sucesso. *Origem: original; mais preciso que `>=` sem limite.*
4. **Desempate determinístico** por timestamp de negócio e depois horário de ingestão, e o MERGE nunca regride. *Origem: original; habilidade (`dropDuplicates` não escolhe a versão correta).*
5. **Fuso explícito:** gravar UTC e local, e declarar o fuso da origem. *Origem: original.*
6. **Incremental entre camadas com checkpoint** (`availableNow`) em vez de filtrar a camada anterior inteira. *Origem: original; habilidade de streaming.*
7. **Tabela registrada e contrato de leitura:** confirmar se o consumidor externo lê deletion vectors antes de habilitar. *Origem: original; habilidade (leitores externos).*
8. **Qualidade executada, não só importada.** Validar chave nula, duplicidade e contagem reconciliada, e falhar quando o contrato quebrar. Faça a checagem só no lote ou na partição afetada, não na tabela inteira a cada execução. *Origem: `%run dataquality` sem uso no original; checagem cara na simulação.*
9. **Preferir o pipeline genérico por config** quando a origem já tem um (como no e-sales): incluir a tabela no config e criar só o silver dela. *Origem: original.*
10. **Exclusão lógica** (`deleted`) vai como campo e o filtro fica no consumo; exclusão física precisa de regra no RD020. *Origem: schema da origem.*

## Ambiente: armadilhas confirmadas

- `ADLS_Parquet` e `ADLS_JSON` usam o linked service `Data_Lake`, que é o **`datalakeproduction01`**. Para testes em QA, use `QA_Data_Lake` (`ADLS_JSON_QA`). Não existe Parquet de QA genérico.
- O cluster `0610-173735-stony885` tem acesso ao `datalakeqa01` configurado no `spark_conf`.
- Para datar a criação de um artefato do ADF, use o **histórico do Git** (`commits?itemPath=`). O Activity Log consultado por `resourceId` com `contains` deu falso negativo.
- Criar o linked service da origem (servidor + credencial do usuário de serviço) faz parte da entrega e depende do requester. O ticket costuma remeter ao AIT.

## Divergência com o Guia TKE

O original usa **bronze/silver** e o guia define **landing → staging → curated**. O silver original grava em `03-curated`. Até haver decisão, nomeie as camadas pelo guia e trate bronze/silver como legado da carga `E-SALES DB`.
