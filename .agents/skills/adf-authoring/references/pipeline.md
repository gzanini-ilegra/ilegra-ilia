# Pipeline, parâmetros e expressões

Referências: [pipelines e atividades](https://learn.microsoft.com/en-us/azure/data-factory/concepts-pipelines-activities), [expressões e funções](https://learn.microsoft.com/en-us/azure/data-factory/control-flow-expression-language-functions), [variáveis de sistema](https://learn.microsoft.com/en-us/azure/data-factory/control-flow-system-variables), [regras de nomes](https://learn.microsoft.com/en-us/azure/data-factory/naming-rules).

## Esqueleto

```json
{
  "name": "pl_exemplo",
  "properties": {
    "parameters": {
      "data_inicio": {"type": "string"},
      "reprocessar": {"type": "bool", "defaultValue": false}
    },
    "variables": {"status": {"type": "String"}},
    "activities": [
      {
        "name": "Executa notebook",
        "type": "DatabricksNotebook",
        "dependsOn": [],
        "policy": {"timeout": "0.02:00:00", "retry": 1, "retryIntervalInSeconds": 120, "secureOutput": false},
        "linkedServiceName": {"referenceName": "ls_databricks", "type": "LinkedServiceReference"},
        "typeProperties": {"notebookPath": "/caminho/notebook", "baseParameters": {"data_inicio": "@pipeline().parameters.data_inicio"}}
      }
    ],
    "annotations": []
  }
}
```

Os nomes acima são ilustrativos. Use o padrão de nomes do contexto da demanda.

## Expressões

- Valor inteiro: `"@pipeline().parameters.x"`. Interpolação em texto: `"pasta/@{pipeline().parameters.x}/"`. Para um `@` literal no início, escreva `@@`.
- Referências comuns: `pipeline().parameters.<p>`, `variables('<v>')`, `activity('<nome>').output`, `pipeline().RunId`, `pipeline().TriggerTime`, `trigger().scheduledTime`, `trigger().outputs.windowStartTime` / `windowEndTime` (tumbling window), `dataset().<p>` dentro do dataset, `linkedService().<p>` dentro do linked service.
- Converta explicitamente: `string()`, `int()`, `bool()`, `formatDateTime(x, 'yyyy-MM-dd')`, `utcNow()`. Datas e fusos fazem parte do contrato. Não presuma UTC nem horário local.
- `activity('<nome>')` só resolve para uma atividade da qual a atual depende, direta ou indiretamente. Renomear uma atividade quebra as expressões que a citam.

## Encadeamento

`dependsOn` lista `{"activity": "<nome>", "dependencyConditions": [...]}` com `Succeeded`, `Failed`, `Skipped` ou `Completed` (sucesso ou falha). Várias dependências se combinam em E. Para "qualquer uma falhou", use atividades intermediárias ou o padrão descrito em [falha](failure.md).

Controle: `IfCondition`, `Switch`, `ForEach` (`isSequential`, `batchCount`; iterações paralelas não garantem ordem), `Until` (com timeout próprio), `ExecutePipeline` (`waitOnCompletion: true` para o pai enxergar o resultado do filho), `SetVariable` (não use para escrever a mesma variável em iterações paralelas de ForEach) e `Lookup` (limites de linhas e tamanho na página oficial).

## Nomes e limites

Pipeline: até 140 caracteres. Atividade: até 55, única no pipeline. Linked service, dataset e data flow: únicos na factory, começam com letra e não aceitam `. + ? / < > * % & : \`. Linked service, dataset e data flow também não aceitam hífen. Parâmetros e variáveis são únicos no pipeline, sem distinção de maiúsculas. Limite flexível de 120 atividades por pipeline, contando as internas. Acima disso, divida em pipelines filhos.
