# Copy activity e Databricks Notebook activity

Referências: [Copy activity](https://learn.microsoft.com/en-us/azure/data-factory/copy-activity-overview), [tolerância a falhas da cópia](https://learn.microsoft.com/en-us/azure/data-factory/copy-activity-fault-tolerance), [mapeamento de schema e tipos](https://learn.microsoft.com/en-us/azure/data-factory/copy-activity-schema-and-type-mapping), [monitoramento da cópia](https://learn.microsoft.com/en-us/azure/data-factory/copy-activity-monitoring), [Databricks Notebook activity](https://learn.microsoft.com/en-us/azure/data-factory/transform-data-databricks-notebook), [formato Delta](https://learn.microsoft.com/en-us/azure/data-factory/format-delta).

## Copy activity

```json
{
  "name": "Copia origem",
  "type": "Copy",
  "dependsOn": [],
  "policy": {"timeout": "0.01:00:00", "retry": 2, "retryIntervalInSeconds": 60},
  "inputs": [{"referenceName": "ds_origem_sql", "type": "DatasetReference", "parameters": {"tabela": "@pipeline().parameters.tabela"}}],
  "outputs": [{"referenceName": "ds_destino_parquet", "type": "DatasetReference", "parameters": {"pasta": "@{pipeline().parameters.pasta}"}}],
  "typeProperties": {
    "source": {"type": "AzureSqlSource", "sqlReaderQuery": {"value": "@concat('SELECT ... WHERE dt >= ''', pipeline().parameters.data_inicio, '''')", "type": "Expression"}},
    "sink": {"type": "ParquetSink", "storeSettings": {"type": "AzureBlobFSWriteSettings"}, "formatSettings": {"type": "ParquetWriteSettings"}},
    "translator": {"type": "TabularTranslator", "typeConversion": true}
  }
}
```

- O tipo de `source` e `sink` depende do conector e do formato (`AzureSqlSource`, `SqlServerSource`, `DelimitedTextSource`, `ParquetSink`...). Confira na página do conector.
- Por padrão, uma linha incompatível faz a cópia falhar (`enableSkipIncompatibleRow` é false). Pular linhas só com decisão explícita, `redirectIncompatibleRowSettings` para registrar as rejeitadas e verificação de `rowsSkipped`.
- Mapeamento explícito (`translator.mappings`) quando o destino tem contrato de colunas. Mapeamento implícito acompanha mudanças da origem sem aviso.
- `dataIntegrationUnits`, `parallelCopies` e `enableStaging` são ajuste de desempenho e custo. Não fixe sem medida.
- Saída útil para validar: `rowsCopied`, `rowsSkipped`, `dataRead`, `dataWritten`, `copyDuration`, `errors` (tabular) e `filesWritten` (binário). Exemplo: `@activity('Copia origem').output.rowsCopied`.
- Query com parâmetro concatenado: valide e escape o valor (aspas) ou use parâmetro do conector quando existir. Parâmetro de pipeline vindo de fora não é confiável.

Delta: a Copy activity não grava Delta Lake no ADLS por um dataset Parquet. Delta é formato de mapping data flow ou do conector Azure Databricks Delta Lake, que usa um cluster. Um dataset Parquet apontado para uma pasta Delta lê arquivos de versões já removidas do log. No pipeline mais comum, a cópia grava Parquet ou CSV numa área de chegada e o notebook converte para Delta.

## Databricks Notebook activity

```json
{
  "name": "Executa notebook",
  "type": "DatabricksNotebook",
  "dependsOn": [{"activity": "Copia origem", "dependencyConditions": ["Succeeded"]}],
  "policy": {"timeout": "0.02:00:00", "retry": 0, "retryIntervalInSeconds": 30, "secureOutput": false},
  "linkedServiceName": {"referenceName": "ls_databricks", "type": "LinkedServiceReference"},
  "typeProperties": {
    "notebookPath": "/Repos/projeto/notebooks/carga",
    "baseParameters": {
      "data_inicio": "@pipeline().parameters.data_inicio",
      "linhas_copiadas": "@{activity('Copia origem').output.rowsCopied}"
    }
  }
}
```

- `notebookPath` começa com `/`. `baseParameters` é um objeto chave-valor. No notebook, os widgets recebem texto, então converta o tipo e valide lá (`dbutils.widgets.get`). Os nomes precisam coincidir com os widgets.
- Saída: o notebook chama `dbutils.notebook.exit(valor)`, e o pipeline lê `@activity('Executa notebook').output.runOutput`. Para JSON, use `.runOutput.<campo>`. O limite é 2 MB. Devolva resumo (contagens, status), não dados.
- Falha: exceção não tratada no notebook faz a atividade falhar. Um `exit` com texto "erro" termina com sucesso. Para falhar por regra, lance exceção no notebook ou teste `runOutput` com Fail activity no pipeline.
- `libraries` (jar, egg, whl, maven, pypi, cran) instala no cluster da execução. Prefira o que o ambiente já define.
- Cluster, pool e autenticação ficam no linked service ([recursos](resources.md)).
