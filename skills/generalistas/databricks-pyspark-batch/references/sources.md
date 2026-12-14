# Fontes e proveniência

Pesquisa em 06/11/2026. Esta é uma síntese própria, não cópia/vendor de uma skill oficial. Os links de branch e `/latest/` são referências vivas, não revisões fixadas. Não houve importação de código ou instalação dos repositórios abaixo. Conferir versão/estado antes de reutilizar exemplos.

| Mantenedor / repositório oficial | Documentação / papel nesta habilidade |
|---|---|
| [Apache Spark](https://github.com/apache/spark) | [Tuning](https://spark.apache.org/docs/latest/sql-performance-tuning.html), [testes PySpark](https://spark.apache.org/docs/latest/api/python/getting_started/testing_pyspark.html): execução distribuída e testes |
| [Python PEPs](https://github.com/python/peps) | [PEP 8](https://peps.python.org/pep-0008/): organização e estilo Python, não performance Spark |
| [Databricks bundle-examples](https://github.com/databricks/bundle-examples) | Exemplos oficiais de estrutura/deploy; referência complementar, não norma de tuning e não implica adotar Jobs/Bundles |
| [Delta Lake](https://github.com/delta-io/delta) | [Batch reads/writes](https://docs.delta.io/delta-batch/): semântica transacional; confirmar diferenças para a versão Databricks |

Documentação primária Databricks consultada: [otimizações](https://learn.microsoft.com/en-us/azure/databricks/optimizations/), [Delta best practices](https://learn.microsoft.com/en-us/azure/databricks/delta/best-practices), [selective overwrite](https://learn.microsoft.com/en-us/azure/databricks/delta/selective-overwrite), [unit testing](https://learn.microsoft.com/en-us/azure/databricks/notebooks/testing).

Limites: skill local não certificada pelos fornecedores; não instala PySpark, cluster, SDK ou linter. Pesquisa documental não comprova benchmark, runtime ou compatibilidade de um cliente. Nenhuma fonte comunitária foi admitida como oficial. Não modificar as skills upstream para incorporar este conteúdo; atualizar esta curadoria e seus registros.
