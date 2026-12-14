# Linked service, dataset, trigger e segredo

Referências: [linked services](https://learn.microsoft.com/en-us/azure/data-factory/concepts-linked-services), [parametrizar linked service](https://learn.microsoft.com/en-us/azure/data-factory/parameterize-linked-services), [ADLS Gen2](https://learn.microsoft.com/en-us/azure/data-factory/connector-azure-data-lake-storage), [Parquet](https://learn.microsoft.com/en-us/azure/data-factory/format-parquet), [compute linked services (Databricks)](https://learn.microsoft.com/en-us/azure/data-factory/compute-linked-services), [Key Vault](https://learn.microsoft.com/en-us/azure/data-factory/store-credentials-in-key-vault), [schedule trigger](https://learn.microsoft.com/en-us/azure/data-factory/how-to-create-schedule-trigger), [tumbling window](https://learn.microsoft.com/en-us/azure/data-factory/how-to-create-tumbling-window-trigger), [parâmetros do trigger](https://learn.microsoft.com/en-us/azure/data-factory/how-to-use-trigger-parameterization).

## Linked service

ADLS Gen2 (`AzureBlobFS`) com identidade gerenciada da factory: informe a `url` e omita as credenciais. A identidade precisa de papel de dados ou ACL no caminho.

```json
{"name": "ls_adls", "properties": {"type": "AzureBlobFS", "typeProperties": {"url": "https://<conta>.dfs.core.windows.net"}}}
```

Segredo por referência ao Key Vault (a identidade da factory precisa de Get/List em secrets ou do papel Key Vault Secrets User):

```json
"password": {"type": "AzureKeyVaultSecret", "secretName": "<nome>", "store": {"referenceName": "ls_keyvault", "type": "LinkedServiceReference"}}
```

`secretVersion` é opcional; sem ela, vale a versão mais recente. O linked service do cofre é `{"type": "AzureKeyVault", "typeProperties": {"baseUrl": "https://<cofre>.vault.azure.net/"}}`.

Azure Databricks: `domain` e um modo de compute: `existingClusterId`, `instancePoolId` ou `newCluster*` (`newClusterVersion`, `newClusterNumOfWorker`, `newClusterNodeType`, `newClusterSparkConf`, `newClusterInitScripts`). A autenticação é `accessToken` (por Key Vault) ou identidade gerenciada (MSI). Confira na página oficial as propriedades da autenticação escolhida. Cluster novo por execução isola e custa inicialização. Cluster existente compartilha estado e fila. Essa é uma decisão de ambiente, não de autoria.

Parâmetros no linked service (`parameters` + `@{linkedService().<p>}`) servem para trocar banco ou conta por execução. Integration runtime, rede gerenciada e private endpoint ficam na habilidade `azure-data-factory`.

## Dataset

```json
{
  "name": "ds_destino_parquet",
  "properties": {
    "type": "Parquet",
    "linkedServiceName": {"referenceName": "ls_adls", "type": "LinkedServiceReference"},
    "parameters": {"pasta": {"type": "string"}},
    "typeProperties": {
      "location": {"type": "AzureBlobFSLocation", "fileSystem": "<container>", "folderPath": {"value": "@dataset().pasta", "type": "Expression"}},
      "compressionCodec": "snappy"
    },
    "schema": []
  }
}
```

O dataset descreve formato e local. A janela e o caminho da execução chegam por parâmetro. `schema` vazio deixa o mapeamento para a atividade. Preencha quando o contrato exigir. Um dataset compartilhado por vários pipelines é contrato: alterá-lo afeta todos.

## Trigger

| | Schedule | Tumbling window |
|---|---|---|
| Pipelines | `pipelines`: lista de `{pipelineReference, parameters}`; `parameters` obrigatório (`{}` se vazio) | `pipeline`: um único |
| Tempo | `recurrence` com `frequency` (Minute, Hour, Day, Week, Month), `interval`, `startTime`, `timeZone` (obrigatório), `schedule` opcional | `frequency` (Minute, Hour, Month), `interval` (mínimo 5 minutos), `startTime`, `endTime`, `delay` |
| Janela | `@trigger().scheduledTime` | `@trigger().outputs.windowStartTime` / `windowEndTime` |
| Reexecução | Sem retry do trigger: falha fica para a policy das atividades ou nova execução | `retryPolicy` (`count`, `intervalInSeconds` ≥ 30), `maxConcurrency` 1–50 obrigatório, dependências entre janelas |

```json
{"name": "tr_diario", "properties": {"type": "ScheduleTrigger", "typeProperties": {"recurrence": {"frequency": "Day", "interval": 1, "startTime": "2026-01-01T06:00:00", "timeZone": "E. South America Standard Time"}},
  "pipelines": [{"pipelineReference": {"referenceName": "pl_exemplo", "type": "PipelineReference"}, "parameters": {"data_inicio": "@formatDateTime(trigger().scheduledTime, 'yyyy-MM-dd')"}}]}}
```

O fuso do exemplo é ilustrativo. Use o do contrato. `startTime` no passado de um tumbling window cria execuções retroativas (backfill) para cada janela, o que é uma carga histórica e precisa de autorização. Trigger criado no JSON fica parado até ser iniciado. Iniciar, parar ou publicar é operação no ambiente, não autoria.
