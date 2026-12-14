---
name: adf-authoring
description: "Escreva e revise JSON do Azure Data Factory: pipeline, dataset, linked service, trigger, Copy activity e Databricks Notebook com parametros, retry/timeout e falha propagada. Use ao criar ou alterar esses artefatos; IR/SHIR, rede, CI/CD e limites ficam em azure-data-factory."
---

# Autoria de artefatos do Azure Data Factory

Habilidade generalista curada pelo ILIA a partir da documentação oficial Microsoft Learn. Não é uma skill publicada pela Microsoft. Não contém regras de cliente; nomes, camadas, contratos e convenções vêm da demanda e do contexto do cliente. Referências verificadas em 13/11/2026; nenhum repositório upstream foi instalado ou executado.

Plataforma (integration runtime/SHIR, rede gerenciada, private endpoints, CI/CD e ARM, custos, limites, conectores fora da lista abaixo, troubleshooting de conector) fica no índice oficial `azure-data-factory`: carregue-o só quando o assunto for esse.

## Escolher a referência

- Esqueleto de pipeline, parâmetros, variáveis, expressões, `dependsOn` e nomes: [Pipeline e expressões](references/pipeline.md).
- Retry, timeout, caminhos de falha e status final da execução: [Falha e retentativa](references/failure.md).
- Copy activity e Databricks Notebook activity com parâmetros e saída: [Atividades](references/activities.md).
- Linked service, dataset, trigger e segredo no Key Vault: [Recursos](references/resources.md).
- Origem e limites: [Fontes oficiais](references/sources.md).

Leia só o que o artefato pede. Propriedade, tipo de conector ou limite não coberto aqui: confirme na página oficial do conector/atividade (o índice `azure-data-factory` lista os links) antes de escrever, em vez de deduzir.

## Escrever o artefato

1. Partir do contrato: origem, destino, formato real (Parquet, CSV, Delta), chave/granularidade, janela, quem dispara e quem consome. Lacuna fica explícita; não inventar caminho, nome de linked service, cluster ou segredo.
2. Parametrizar o que varia por execução ou ambiente (janela, caminho, nome de tabela) e manter fixo o que é contrato. Parâmetro de pipeline é imutável durante a execução; estado intermediário vai em variável.
3. Definir para cada atividade o `policy` (timeout, retry, intervalo) de acordo com a operação: retry só em passo idempotente, timeout menor que o padrão de 12 horas quando a duração esperada for conhecida.
4. Garantir que falha de negócio ou técnica deixe a execução com status Failed, salvo decisão explícita em contrário. Caminho Upon Failure sozinho transforma falha em sucesso.
5. Segredos por referência (`AzureKeyVaultSecret` ou identidade gerenciada), nunca literais no JSON. `secureOutput` em atividade cuja saída traga dado sensível.
6. Validar o JSON (sintaxe, referências entre recursos, nomes) e entregar com o que foi verificado. JSON escrito não é pipeline publicado nem execução bem-sucedida.

## Artefato e permissão de execução

Escrever ou revisar o JSON não autoriza publicar, disparar, iniciar trigger ou depurar em ambiente compartilhado. Debug run e trigger iniciado consomem compute e podem gravar dados: seguem a autorização da tarefa. Quando o pedido é o artefato operacional, implementar as atividades reais (cópia, notebook, falha) sem trocá-las por Wait ou atividade fictícia; simulação só quando pedida, identificada como tal.

Valores de exemplo (datas, caminhos, nomes de cluster) não viram requisito. Diferença entre o JSON exportado do ambiente e o versionado no Git deve ser apontada, não resolvida em silêncio.
