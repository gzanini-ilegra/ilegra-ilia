# Fontes e proveniência

Pesquisa em 13/11/2026 na documentação Microsoft Learn (`/azure/synapse-analytics/sql/`). Esta é uma síntese própria, não cópia nem vendor de skill oficial. As páginas são referências vivas, sem revisão fixada. Nenhum código ou repositório foi importado ou instalado. Confirme o estado atual da página antes de reutilizar um exemplo.

| Tema | Páginas oficiais |
|---|---|
| Delta no serverless | [query-delta-lake-format](https://learn.microsoft.com/en-us/azure/synapse-analytics/sql/query-delta-lake-format), [resources-self-help-sql-on-demand](https://learn.microsoft.com/en-us/azure/synapse-analytics/sql/resources-self-help-sql-on-demand) |
| Views, OPENROWSET, partições | [create-use-views](https://learn.microsoft.com/en-us/azure/synapse-analytics/sql/create-use-views), [develop-openrowset](https://learn.microsoft.com/en-us/azure/synapse-analytics/sql/develop-openrowset), [query-parquet-files](https://learn.microsoft.com/en-us/azure/synapse-analytics/sql/query-parquet-files), [query-specific-files](https://learn.microsoft.com/en-us/azure/synapse-analytics/sql/query-specific-files) |
| External tables e CETAS | [develop-tables-external-tables](https://learn.microsoft.com/en-us/azure/synapse-analytics/sql/develop-tables-external-tables), [develop-tables-cetas](https://learn.microsoft.com/en-us/azure/synapse-analytics/sql/develop-tables-cetas) |
| Acesso ao storage | [develop-storage-files-storage-access-control](https://learn.microsoft.com/en-us/azure/synapse-analytics/sql/develop-storage-files-storage-access-control), [tutorial-external-tables-using-managed-identity](https://learn.microsoft.com/en-us/azure/synapse-analytics/sql/tutorial-external-tables-using-managed-identity) |
| Tipos, desempenho e custo | [best-practices-serverless-sql-pool](https://learn.microsoft.com/en-us/azure/synapse-analytics/sql/best-practices-serverless-sql-pool), [data-processed](https://learn.microsoft.com/en-us/azure/synapse-analytics/sql/data-processed) |

A semântica do log Delta (arquivos de versões removidas que continuam na pasta até o VACUUM) vem do [projeto Delta Lake](https://github.com/delta-io/delta) e da documentação Delta do Databricks. Ela fundamenta o aviso contra ler a pasta Delta como Parquet comum. A página de external tables do Synapse não traz esse aviso de forma explícita.

Pontos não confirmados nas páginas lidas: a lista exata dos recursos do protocolo Delta não suportados além da frase "Delta Lake 1.0", que cita deletion vectors e checkpoints v2 como exemplos, e preço por TB (consulte a página de preços vigente). A página de views usa `Latin1_General_BIN2` num exemplo CSV, e a recomendação UTF-8 para Parquet/Delta vem das páginas de Delta e de boas práticas.

Limites: skill local, não certificada pela Microsoft. Não comprova permissão, existência de objeto nem execução em um workspace. Não modifique a skill upstream `azure-synapse-analytics` para incorporar este conteúdo: atualize esta curadoria e seus registros.
