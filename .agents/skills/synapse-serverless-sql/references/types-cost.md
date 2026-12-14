# Tipos, collation e custo

Referências: [boas práticas do serverless](https://learn.microsoft.com/en-us/azure/synapse-analytics/sql/best-practices-serverless-sql-pool), [dado processado](https://learn.microsoft.com/en-us/azure/synapse-analytics/sql/data-processed), [estatísticas](https://learn.microsoft.com/en-us/azure/synapse-analytics/sql/develop-tables-statistics), [tipos de dados](https://learn.microsoft.com/en-us/azure/synapse-analytics/sql/develop-tables-data-types), [leitura de texto UTF-8](https://learn.microsoft.com/en-us/azure/synapse-analytics/troubleshoot/reading-utf8-text).

## Tipos

- Schema inferido amplia os tipos. Strings de Parquet viram `varchar(8000)`, e o tamanho declarado pesa na memória e no plano. Declare com `WITH` o menor tipo que cabe no contrato e confira o resultado com `sp_describe_first_result_set`.
- Strings de Parquet, Delta e CSV UTF-8: `varchar` com collation UTF-8 (`Latin1_General_100_BIN2_UTF8`), na coluna ou no banco. `nvarchar` só para CSV UTF-16. Sem collation UTF-8, acentos podem vir trocados e o filtro em Parquet perde eficiência.
- `BIN2` compara por código binário, com distinção de maiúsculas e acentos. Se o consumidor precisar de comparação sem distinção, a regra vai na consulta ou numa coluna derivada, e é preciso avisar o consumidor.
- Chaves de JOIN e GROUP BY: prefira inteiros. `decimal` com precisão e escala do contrato. Datas como `date` ou `datetime2`, conferindo o fuso gravado pelo produtor.

## Desempenho

- Storage e workspace na mesma região.
- Arquivos entre 100 MB e 10 GB, de tamanhos parecidos. Muitos arquivos pequenos (comuns em Delta sem OPTIMIZE) encarecem a leitura. A correção é no produtor.
- Converta CSV ou JSON grandes para Parquet ou Delta antes de expor.
- Estatísticas são criadas automaticamente por amostragem. Em CSV, crie manualmente nas colunas de filtro, JOIN e GROUP BY se não houver.

## Custo

A cobrança é por dado processado: dados e metadados lidos do storage, resultados intermediários e escrita de CETAS, arredondados para cima por MB, com mínimo de 10 MB por consulta. DDL (exceto `CREATE STATISTICS`) e consultas só de metadados não contam. Selecionar só as colunas e partições necessárias reduz o volume lido. Uma view com `SELECT *` sobre a tabela inteira transfere o custo para cada consulta do consumidor.

Limite de gasto: `sp_set_data_processed_limit` (diário, semanal, mensal). Uso: `sys.dm_external_data_processed`. Ao atingir o limite, novas consultas são rejeitadas, mas a que está em curso não é interrompida. Configurar o limite é uma operação de administração do workspace.
