# Fontes e proveniência

Pesquisa em 13/11/2026 na documentação Microsoft Learn (`/azure/data-factory/`). Esta é uma síntese própria, não cópia nem vendor de skill oficial. As páginas são referências vivas, sem revisão fixada. Nenhum código, template ou repositório foi importado ou instalado. Confirme o estado atual da página antes de reutilizar um exemplo.

| Tema | Páginas oficiais |
|---|---|
| Pipeline, policy, dependências, limites de nome e quantidade | [concepts-pipelines-activities](https://learn.microsoft.com/en-us/azure/data-factory/concepts-pipelines-activities), [naming-rules](https://learn.microsoft.com/en-us/azure/data-factory/naming-rules) |
| Expressões e variáveis de sistema | [control-flow-expression-language-functions](https://learn.microsoft.com/en-us/azure/data-factory/control-flow-expression-language-functions), [control-flow-system-variables](https://learn.microsoft.com/en-us/azure/data-factory/control-flow-system-variables) |
| Falha e status | [tutorial-pipeline-failure-error-handling](https://learn.microsoft.com/en-us/azure/data-factory/tutorial-pipeline-failure-error-handling), [control-flow-fail-activity](https://learn.microsoft.com/en-us/azure/data-factory/control-flow-fail-activity) |
| Copy activity | [copy-activity-overview](https://learn.microsoft.com/en-us/azure/data-factory/copy-activity-overview), [copy-activity-fault-tolerance](https://learn.microsoft.com/en-us/azure/data-factory/copy-activity-fault-tolerance), [copy-activity-schema-and-type-mapping](https://learn.microsoft.com/en-us/azure/data-factory/copy-activity-schema-and-type-mapping), [format-delta](https://learn.microsoft.com/en-us/azure/data-factory/format-delta) |
| Databricks | [transform-data-databricks-notebook](https://learn.microsoft.com/en-us/azure/data-factory/transform-data-databricks-notebook), [compute-linked-services](https://learn.microsoft.com/en-us/azure/data-factory/compute-linked-services) |
| Recursos e segredos | [concepts-linked-services](https://learn.microsoft.com/en-us/azure/data-factory/concepts-linked-services), [connector-azure-data-lake-storage](https://learn.microsoft.com/en-us/azure/data-factory/connector-azure-data-lake-storage), [store-credentials-in-key-vault](https://learn.microsoft.com/en-us/azure/data-factory/store-credentials-in-key-vault) |
| Triggers | [how-to-create-schedule-trigger](https://learn.microsoft.com/en-us/azure/data-factory/how-to-create-schedule-trigger), [how-to-create-tumbling-window-trigger](https://learn.microsoft.com/en-us/azure/data-factory/how-to-create-tumbling-window-trigger) |

Pontos não confirmados nas páginas lidas e tratados com cautela no texto: `secureInput` (aparece em páginas de atividades específicas, não na página geral da policy), `rowsRead` na saída da cópia, retry da própria Fail activity, retry de schedule trigger (a página não oferece `retryPolicy`) e as propriedades de MSI do linked service Databricks (a página de compute foi lida parcialmente). Divergência registrada: a página geral aceita pipeline iniciando por número ou sublinhado, enquanto `naming-rules` pede letra. Na dúvida, comece por letra.

Limites: skill local, não certificada pela Microsoft. Não instala SDK, CLI ou IR e não comprova publicação, execução ou permissão em uma factory. Não modifique a skill upstream `azure-data-factory` para incorporar este conteúdo: atualize esta curadoria e seus registros.
