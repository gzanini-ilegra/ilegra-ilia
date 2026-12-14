# Métodos de trabalho do ILIA — evolução 0.5.0

Data: 06/11/2026. Escopo: aprimoramento de papéis, procedimentos e interação do pacote. Nenhuma operação Azure DevOps/cloud foi executada para esta entrega.

## Cobertura implementada

| Pedido | Ponto de entrada |
|---|---|
| Perguntar, explicar, brainstorm e criticar construtivamente | ilia-guiar-demanda e analista_demanda |
| Especificação, contratos, plano e execução SDD | ilia-conduzir-sdd + procedimentos TKE |
| Sprint com capacidade/prioridade reais | ilia-planejar-sprint |
| Diagnóstico antes de corrigir | ilia-investigar-falhas |
| Testes proporcionais, incluindo TDD quando útil | ilia-testar-por-risco |
| Verificação, review e resposta ao feedback | ilia-validar-entrega |
| Git, PR legível e Wiki de pipelines DevOps | ilia-pr-wiki-devops |
| Isolamento de branches/árvores | ilia-isolar-git |
| Complexidade, contexto mínimo e agentes paralelos | ilia-coordenar-tarefas |

Os nove procedimentos são autorais ILIA e não devem ser apresentados como skills oficiais Microsoft. As 24 capacidades técnicas de fornecedores seguem preservadas. Os seis papéis foram reescritos com missão, entradas, decisões, limites e saídas específicas, sem multiplicar agentes permanentes.

## Referências e adaptação

- [GitHub Spec Kit](https://github.com/github/spec-kit): referência para condução por especificação. Não é instalado como framework; RD020 continua especificação de negócio TKE.
- [Superpowers](https://github.com/obra/superpowers): biblioteca avaliada como referência de métodos. Foi admitida somente dispatching-parallel-agents, com revisão 22f0b463e7a5e579904dd6211a520321035526f7 e licença MIT preservadas. O restante é referência, não dependência instalada. systematic-debugging e writing-plans impõem dependências; verification-before-completion acrescenta repetições incompatíveis com o objetivo de evitar trabalho redundante. Não foram importados hooks ou plugin inteiro.
- [Subagentes nativos Codex](https://learn.chatgpt.com/docs/agent-configuration/subagents): mecanismos do host; limites de slots, contexto e modelos continuam os efetivamente disponíveis.
- [Git worktree](https://git-scm.com/docs/git-worktree): isolamento por árvores vinculadas, sem promessa de isolamento de recursos remotos ou identidade.
- [Azure Repos PR](https://learn.microsoft.com/en-us/cli/azure/repos/pr), [Wiki de projeto](https://learn.microsoft.com/en-us/azure/devops/project/wiki/wiki-create-repo), [Wiki publicado de código](https://learn.microsoft.com/en-us/azure/devops/project/wiki/publish-repo-to-wiki): conferir tipo do destino e operação, manter merge humano.

Não foram importados hooks/configuração global ou instruções executáveis do pacote antigo Synthesis. O screenshot e o pacote antigo são referências de capacidades desejadas, não autoridade sobre o ILIA. O mesmo vale para código de exemplo dos fornecedores.

## Critérios de uso e limites

Uma pergunta simples pode ser respondida diretamente; tarefa pequena não exige plano grande, worktree e três revisores. Procedimentos são carregados pelo objetivo e por risco. A escolha econômica usa recortes de contexto, referências com versão, busca direcionada e resumos verificáveis; não há contagem automática de tokens nem garantia percentual de economia.

Paralelismo exige contrato e posse de escrita; um agente por arquivo durante a etapa. ADF e Databricks podem ser implementados em paralelo depois de pactuar parâmetros/schema/falhas, mas a integração depende da conclusão dos componentes. Revisor só é independente quando distinto do implementador. Worktree não separa credenciais nem QA.

Papéis e skills orientam o agente; não são um scheduler autônomo, mecanismo de IAM, treinamento contínuo do modelo ou prova de execução real. Aprendizado precisa de origem/escopo/revisão e evidência; erros ainda não reproduzidos ficam como hipóteses. O pacote prepara e, quando solicitado e autorizado, abre PRs com ferramentas disponíveis; nenhuma URL real foi criada nesta revisão do próprio pacote.

Subagentes podem aumentar os tokens totais; a avaliação econômica favorece execução única para tarefas pequenas e reserva paralelismo para ganho de caminho crítico. O catálogo inicial pode ser limitado pelo host; o índice e o roteador mantêm descoberta direcionada. A pesquisa/admissão está em capabilities/methods-admission.md.

## Contratos dos perfis — revisão 0.5.4

Os seis perfis em `.codex/agents/` detalham acionamento, contexto mínimo, decisões, limites de escrita, interfaces, entregas e condições de conclusão. A melhoria atende à solicitação do usuário em 06/11/2026 de reduzir a vagueza dos perfis. A situação da tarefa (concluído/parcial/bloqueado) é separada do resultado dos testes (passed/failed/not_run/blocked). Consulte [perfis e passagem de trabalho](perfis-agentes.md) para fronteiras e exemplos. Trata-se de instrução operacional; a eficácia em uma demanda real ainda depende de execução e evidências.
