# Plano e custo do batch

Começar pelas [recomendações Databricks](https://learn.microsoft.com/en-us/azure/databricks/optimizations/) e pelo [tuning Spark](https://spark.apache.org/docs/latest/sql-performance-tuning.html), usando a versão compatível com o ambiente.

- Projetar colunas e filtrar cedo quando isso preservar a regra. Verificar pushdown/pruning no plano, em vez de assumir que houve redução de leitura.
- Preferir expressões SQL/DataFrame nativas a processamento Python linha a linha quando equivalentes. Avaliar UDF somente quando necessária, incluindo custo de serialização e suporte da versão.
- Ações independentes sobre a mesma linhagem podem repetir trabalho. Não afirmar que cada `isEmpty()` sempre faz full scan: plano, estatísticas e versão influenciam a execução. Consolidar métricas de qualidade compatíveis numa agregação; duplicidade por chave pode exigir uma etapa própria com shuffle.
- `collect()`/`toPandas()` levam dados ao driver; limitar a resultados sabidamente pequenos. Não substituir transformações distribuídas por loops Python sobre todos os registros.
- Broadcast depende de tamanho e memória; repartition/coalesce dependem de distribuição e tamanho de arquivos. Cache só quando o intermediário é reutilizado e o benefício supera materialização/memória; liberar com `unpersist()` quando aplicável.
- Para tabelas Delta no Databricks, a [orientação específica](https://learn.microsoft.com/en-us/azure/databricks/delta/best-practices) desaconselha Spark caching por perda de data skipping e risco de dados desatualizados por identificadores diferentes. Não generalizar o cache genérico do Apache Spark para esse caso nem confundir Spark cache com disk cache do Databricks.
- Avaliar AQE, estatísticas e skew antes de forçar hints. Não definir quantidade fixa universal de partições nem usar `coalesce(1)` como padrão de saída.
- Recomendações Databricks de Photon, liquid clustering, managed tables e deletion vectors dependem de recursos, custos, protocolos e leitores externos. Não habilitar automaticamente nem declarar compatibilidade sem validar o contrato do consumidor.

Evidência para comparar alternativas: mesmo conjunto e regra, resultado reconciliado, Runtime/compute, condições de cache, arquivos/bytes lidos e reescritos, shuffle/spill e duração. Uma única execução ou teste minúsculo não comprova ganho geral.
