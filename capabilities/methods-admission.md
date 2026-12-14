# Admissão de métodos — 06/11/2026
+
+Solicitação: aprimorar papéis, SDD, perguntas, planejamento, debug, PR/Wiki, worktrees, execução paralela e eficiência de contexto.
+
+Instalado dentro do pacote (não global): obra/superpowers, dispatching-parallel-agents, revisão 22f0b463e7a5e579904dd6211a520321035526f7, licença MIT. Conteúdo upstream preservado, sem dependência obrigatória adicional, hooks, MCP ou configuração global. Catálogo e lock registram os bytes e a proveniência. Não é uma skill oficial Microsoft.
+
+Nove procedimentos próprios ILIA fazem a integração dos métodos ao ambiente, em skills/procedimentos/gerais. Eles preservam SDD com RD020 e limites de execução TKE. Fontes gerais: Git oficial, documentação OpenAI de subagentes/skills, Microsoft Learn de Azure Repos/Wiki/sprints, GitHub Spec Kit e Superpowers. Esses repositórios são fontes de conhecimento; a plataforma de entrega do cliente é Azure Repos/Wiki.
+
+Spec Kit foi avaliado como referência de SDD, sem instalar CLI, .specify, constituição, hooks ou comandos dependentes de framework. Superpowers systematic-debugging, writing-plans, using-git-worktrees e verification-before-completion foram avaliados; suas dependências e procedimentos universais não foram incorporados como regras do pacote. A imagem/pasta Synthesis fornecida pelo usuário é referência de capacidades desejadas, sem execução de seus scripts ou herança de instruções globais.
+
+Não há garantia de redução percentual de custo nem controle de preços/modelos pelo arquivo da skill. Docs oficiais de subagentes destacam overhead em tokens: contexto focado e paralelismo podem reduzir o caminho crítico e ruído, mas custar mais que um só agente. O pacote escolhe a menor execução suficiente, com rastreabilidade.
+
+Fontes: https://github.com/obra/superpowers ; https://github.com/github/spec-kit ; https://git-scm.com/docs/git-worktree ; https://learn.chatgpt.com/docs/agent-configuration/subagents ; https://learn.chatgpt.com/docs/build-skills ; https://learn.microsoft.com/en-us/cli/azure/repos/pr ; https://learn.microsoft.com/en-us/azure/devops/project/wiki/wiki-create-repo .
+
Catálogo de referência por habilidade/caso de uso em docs/references/superpowers.md e capabilities/reference-repositories.json. A consulta não muda a seleção instalada nem a revisão fixada no lock.
