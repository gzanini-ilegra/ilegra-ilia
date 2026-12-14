# Falha, retry e timeout

Referências: [tratamento de falha e status do pipeline](https://learn.microsoft.com/en-us/azure/data-factory/tutorial-pipeline-failure-error-handling), [Fail activity](https://learn.microsoft.com/en-us/azure/data-factory/control-flow-fail-activity), [policy das atividades](https://learn.microsoft.com/en-us/azure/data-factory/concepts-pipelines-activities), [troubleshooting de orquestração](https://learn.microsoft.com/en-us/azure/data-factory/pipeline-trigger-troubleshoot-guide).

## Policy da atividade

| Propriedade | Padrão | Uso |
|---|---|---|
| `timeout` | 12 horas (mínimo 10 minutos), formato `d.hh:mm:ss` | Limite da duração esperada, com folga. Não deixe o padrão por omissão em passo de minutos. |
| `retry` | 0 | Só em passo idempotente ou cuja reexecução não duplique dados. |
| `retryIntervalInSeconds` | 30 | Intervalo compatível com a causa esperada (throttling, cluster subindo). |
| `secureOutput` | false | true quando a saída tiver segredo ou dado sensível; a saída deixa de ir para o monitoramento. |

Retry repete a atividade inteira. Um notebook que grava por append e falha depois da gravação duplica dados no retry. Corrija a idempotência no notebook (MERGE, substituição seletiva) antes de ligar retry. Timeout também encerra a atividade no meio, e a operação externa (job no cluster) pode precisar ser cancelada ou verificada.

## Como o status final é decidido

O ADF avalia as atividades folha. Se uma folha foi pulada (Skipped), avalia o pai dela. A execução é Succeeded se e somente se todas as avaliadas tiverem sucesso.

| Padrão | Ligações | Status quando a atividade falha |
|---|---|---|
| Try-catch | Só Upon Failure | **Succeeded**: a falha é engolida |
| Do-if-else | Upon Failure + Upon Success | Failed |
| Do-if-skip-else | Upon Failure + Upon Success + Upon Skip | Succeeded |
| Upon Completion | Sozinho (não combina com Success/Failure) | Depende do resultado da folha seguinte |

Consequência: uma atividade de notificação ou log ligada só em Upon Failure faz o pipeline terminar com sucesso, e o trigger, o pipeline pai e o monitoramento não veem a falha.

## Propagar a falha

Para tratar (notificar, registrar) e ainda falhar, termine o caminho de falha com uma Fail activity:

```json
{
  "name": "Falha propagada",
  "type": "Fail",
  "dependsOn": [{"activity": "Registra erro", "dependencyConditions": ["Completed"]}],
  "typeProperties": {
    "message": "@{activity('Executa notebook').error.message}",
    "errorCode": "@{activity('Executa notebook').error.errorCode}"
  }
}
```

`message` e `errorCode` são obrigatórios e aceitam expressão. Prefira uma mensagem que identifique etapa e execução (`pipeline().RunId`) sem dado sensível.

Validação de negócio (contagem zero, arquivo ausente, valor fora do contrato): use `IfCondition` ou `Switch` com Fail activity no ramo inválido. Não deixe a execução seguir com sucesso.

Pipeline filho: `ExecutePipeline` com `waitOnCompletion: true` falha quando o filho falha. Com `false`, o pai só confirma o disparo.

ForEach: a falha de uma iteração faz o ForEach falhar depois de as iterações terminarem. Se cada item precisar de tratamento próprio, trate dentro da iteração e consolide o resultado.

## Revisar

Para cada atividade, pergunte o que acontece se ela falhar, se passar do tempo ou se for repetida. Confira se o status final reflete isso. Evidência de comportamento vem de execução autorizada ou do histórico de execuções. Ler o JSON mostra a intenção, não o resultado.
