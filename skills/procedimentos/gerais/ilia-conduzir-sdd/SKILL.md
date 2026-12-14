---
name: ilia-conduzir-sdd
description: "Conduza SDD: esclarecer especificação, mapear critérios para contratos, plano, tarefas, implementação e evidências. Use em alterações que precisam de rastreabilidade; RD020 continua sendo a especificação de negócio TKE."
---

# Planejar e executar por especificação

[Política de segurança](../../../../SECURITY.md) antes de credenciais/operações externas; pedido local/documental não exige login. Manutenção e contexto do cliente: fonte viva em [project.json](../../../../.ilia/project.json).

Use Spec-Driven Development como condução por especificação verificável, não como instalação obrigatória de um framework. Para TKE, RD020 e critérios aprovados são a fonte de negócio; o guia define padrões e o plano descreve decisões técnicas. Não criar uma segunda especificação concorrente nem executar comandos de Spec Kit/Synthesis por associação.

1. Leia pedido, documento/versão e implementação pertinente. Registre objetivo, comportamento atual/desejado, escopo, exclusões relevantes, critérios e fonte de cada requisito. Identifique ambiguidades e contradições que alterem a implementação. Reutilize decisões já confirmadas; não pedir novamente permissões existentes.
2. Faça perguntas dirigidas às lacunas decisivas. Uma especificação aparentemente preenchida pode ser incoerente. Só bloqueie a etapa dependente; continue investigação/local que não depende da lacuna.
3. Defina contratos antes de dividir componentes: entrada/saída, parâmetros, schema, chave, lote/run_id, caminhos, estratégia de carga e propagação de falhas. Registre alternativas quando uma interface do guia estiver em validação. “Delta” não resolve sozinho o consumo SQL.
4. Escreva plano proporcional ao impacto: artefatos por repositório, dependências, ordem, responsável funcional, critérios de conclusão e testes adequados ao risco. Para correção pequena, um plano curto basta. Uma tarefa deve ser executável sem inventar negócio e deixar uma evidência verificável.
5. Implemente no repo de produto, confira os critérios e registre divergências. Se surgir mudança de requisito, atualizar a especificação/plano correspondente antes da implementação que depende dela; não ajustar a narrativa para fazer um resultado incorreto parecer aceito.
6. Relacione critério → alteração/commit → teste/evidência → resultado ou pendência. Prepare Wiki e PR legíveis, com limites claros, e deixe a aprovação/merge humanos no fluxo TKE.

TDD é uma técnica complementar para comportamentos testáveis; SDD define o que deve acontecer e por quê. Não exigir teste artificial para uma mudança só documental; não usar teste unitário como substituto de validação do consumidor ou do negócio. Não tratar “arquivo gerado”, “pipeline submetido” e “entrega validada” como sinônimos.

Registre uma memória de retomada curta: decisão atual, artefatos/commit, critérios cobertos, pendências e próximo passo. Evidências e fatos duráveis ficam em arquivos com origem; o histórico completo do chat não é a especificação.
