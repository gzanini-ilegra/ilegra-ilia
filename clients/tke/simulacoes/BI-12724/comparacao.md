# Comparação: simulação ILIA × entrega original (BI-12724)

Fontes abertas só nesta fase, em 08/11/2026 e somente para leitura: comentários do ticket (nenhum), subtarefas BI-12726 e BI-12838, o PR 1146 `esales-db_pecaproduto` e os artefatos dele na `main` do Git do ADF.

## Contaminação da simulação (correção)

O preflight concluiu, pelo Activity Log, que `SQL_Server_ESALES_QA` e `SQL_Server_ESALES_PROD` existiam antes da entrega. **Estava errado.** O histórico do Git mostra os dois criados em **07/10/2026**, pela própria entrega original. A consulta ao Activity Log provavelmente falhou por diferença de maiúsculas no `resourceId` (`linkedServices` × `linkedservices`), e a ausência de eventos foi lida como prova.

Impacto: a simulação usou a conexão da entrega original. Quem pegasse a demanda do zero precisaria pedir ao requester o servidor (o ticket diz "informação no AIT") e a senha do `svc_dataanalytics_la`, e cadastrar o linked service. Isso não entra nos 36 min e é a principal dependência externa da demanda.

## Tempo

| | Simulação | Original |
|---|---|---|
| Período | 08/11, das 17:57 às 18:33 (36 min corridos, ~26 min de trabalho) | ticket criado em 08/10 10:09 e concluído em 13/10 |
| Desenvolvimento registrado | — | commits de 07/10, das 15:54 às 17:49, e de 08/10, das 10:26 às 10:57 (horário de Brasília): **~2h30 de atividade no Git**, mais os linked services no mesmo dia 07/10 |
| PR | sem PR (POC) | PR 1146 criado e concluído em 35 s (08/10 11:03), sem revisão registrada |
| Subtarefas | — | abertas e fechadas em segundos (13/10 e 29/10), só para registro |

Observação: o desenvolvimento começou em 07/10, **antes** de o ticket ser criado (08/10). Os 5 dias corridos do ticket refletem fila e fechamento, não esforço.

## Estimativa no Jira

| Item | Story points | Estimativa original | Tempo lançado |
|---|---|---|---|
| BI-12724 (história) | **2** | 3d agregado (24 h, dias de 8 h) | nenhum worklog |
| BI-12726 Desenvolvimento | — | 1d 4h (12 h) | nenhum worklog |
| BI-12838 Análise de Negócio | — | 1d 4h (12 h) | nenhum worklog |

Sprint: BI Sprint 178 (05/10 a 18/10/2026).

## Solução

| Aspecto | Simulação (`ilia_esales_PecaProduto`) | Original (`E-SALES DB`) |
|---|---|---|
| Desenho | pipeline dedicado a uma tabela | **pipeline genérico por metadados**: lê `05-system/pipeline_config/E-SALES DB.json` e uma tabela de watermark Delta, com ForEach por tabela. Já nasce pronto para outras tabelas do e-sales |
| Origem | `SQL_Server_ESALES_QA` | `SQL_Server_ESALES_PROD` (dataset parametrizado `SQL_Server_ESALES_DB`) |
| Watermark | `COALESCE(dataAtualizacao, dataCriacaoObjeto) >= wm`, arquivo JSON em `05-system` | **uma** coluna por tabela (`watermark_column` na tabela de controle), com janela `> wm AND <= início da execução`; controle em tabela Delta via `ADDL_dbcluster` |
| Registro novo com `dataAtualizacao` nula | coberto pelo `COALESCE` | **não coberto**: o run de 08/11 mostra `watermark_column = dataAtualizacao` (só ela). `dataCriacaoObjeto`, pedida no ticket para novos registros, não entra no filtro |
| Pré-checagem | não | `COUNT(*)` na janela; só copia se houver registro |
| Camadas | landing → staging → curated (guia TKE) | landing → **bronze → silver**: `/E-SALES DB/bronze` (genérico) e `/E-SALES DB/silver/silver_dbo_pecaproduto` |
| Chave / MERGE | `id`, MERGE em curated | dentro dos notebooks bronze e silver (não lidos) |
| Agenda | documentada, sem trigger | trigger `E-SALES DB 0100 UTC-3`, diário à 01:00 (America/Sao_Paulo), **ativo** |
| Lake | `datalakeqa01`, pasta `ilia/` | dataset `ADLS_Parquet` (lake de produção) |

## Leitura

- **A definição do ticket foi suficiente para construir uma carga funcional.** Todos os critérios testáveis sem alterar a origem passaram. O que faltou no ticket (chave, servidor, schema) foi resolvível pela própria origem, **exceto a credencial e o servidor**, que vieram da entrega original.
- **O original foi além do ticket:** fez um pipeline genérico de CDC, reutilizável para outras tabelas. Essa decisão de arquitetura não está escrita na definição; é conhecimento do time.
- **A simulação foi mais aderente ao guia TKE** nas camadas (staging/curated × bronze/silver) e na cobertura de registros novos (`COALESCE`), e mais conservadora no uso de ambiente (só QA).
- **A janela do original fecha no início da execução** (`<= new_watermark`), o que evita perder registros gravados durante a cópia. A simulação usa `>=` sem limite superior e depende do MERGE para absorver repetição. Os dois são válidos; o do original é mais preciso.
- **Gaps de processo vistos no original:** PR concluído em 35 s sem revisão e desenvolvimento iniciado antes do ticket. São pontos para o fluxo de entrega, não para o código.

## Limpeza pendente (artefatos da simulação)

- ADF: branch `ilia` (não publicado).
- Databricks: `/Users/gabriel.zanini@ilegra.com/ilia/`.
- Lake QA: pasta `ilia/` em `01-landing`, `02-staging`, `03-curated` e `05-system`.

## Revisão de código: silver original × curated da simulação (08/11/2026)

Fonte: `silver_dbo_pecaproduto.ipynb` exportado pela pessoa.

| Ponto | Original (silver) | Simulação (curated) | Melhor |
|---|---|---|---|
| Chave do MERGE | `uuid`, **anulável** na origem | `id`, PK `NOT NULL` | simulação. Com `uuid` nulo, o `row_number` junta todos os nulos e mantém 1; no MERGE, `NULL = NULL` nunca casa e cada execução reinsere. Risco a medir: `COUNT(*) WHERE uuid IS NULL` |
| Registro novo sem `dataAtualizacao` | não entra no filtro do ADF; se entrar, `event_ts` nulo e nunca atualiza (`s.event_ts > t.event_ts` com nulo é falso) | `COALESCE` com `dataCriacaoObjeto` | simulação |
| Incremental entre camadas | Structured Streaming `availableNow` com checkpoint: exactly-once e reprocessamento controlado | filtro por `_run_id` em staging | original |
| Desempate de versões | `event_ts` e depois `_landing_ingested_at`, determinístico | só `_watermark`, empate não determinístico | original |
| Fuso | `event_ts` em UTC + `event_ts_local` | não trata | original |
| Tabela | registrada (`ESALES_DB.silver_dbo_pecaproduto`), com deletion vectors desligados para consumidores externos | só caminho Delta, sem registro | original |
| Reuso | bronze genérico + config | específico de uma tabela | original |
| Validação e falha | `%run dataquality` importado, mas não usado no notebook | falha com chave nula, coluna ausente ou chave duplicada | simulação |
| Custo por execução | MERGE só do microlote | checagem de duplicidade lê o curated inteiro a cada execução; uma partição de staging por execução | original |

**Veredito:** diferente, e não melhor no conjunto. A simulação acerta mais na **correção do dado** (chave e registros novos), e o original é bem mais **maduro como engenharia** (streaming com checkpoint, desempate, fuso, tabela registrada, reuso). A habilidade `databricks-pyspark-batch` disponível no pacote **não foi carregada** durante a simulação; os padrões de checkpoint, fuso e registro de tabela que ela cobre ficaram de fora.
