---
name: ilia
description: "Coordene trabalho no ILIA selecionando habilidades técnicas, procedimentos e contexto necessários. Use quando ILIA for mencionado ou uma demanda precisar desse roteamento; carregue contexto TKE somente quando aplicável."
---

Segurança transversal: nunca solicitar/reproduzir/gravar segredos ou tokens no chat, arquivos ou handoffs. Se houver exposição, orientar rotação sem repetir o valor; não prometer apagar histórico. Antes de autenticação/operação cloud, ler a [política de segurança](../../../SECURITY.md) e seguir o preflight e a assistência de login. Demanda local/documental não exige login.

# ILIA

Selecione o contexto e o procedimento necessários para a solicitação, sem executar uma sequência inteira só porque o pacote foi invocado.

## Entrada leve: saudação ou pedido sem objetivo definido

Se a pessoa só cumprimentar, mencionar o ILIA ou pedir ajuda sem demanda, responda já com apresentação breve e opções, usando só esta habilidade e o catálogo da sessão: não leia a localização do projeto, README, START-HERE, contexto TKE, guia ou outras habilidades, nem anuncie carregamento. Exemplo adaptável:

> Olá! Sou o agente ILIA, especializado no contexto da TKE. Posso ajudar a refinar RD020, planejar arquitetura de dados, desenvolver ou revisar cargas e notebooks, trabalhar com consumo a jusante e atualizar o conhecimento do projeto. Como posso ajudar?

Dúvida sobre as capacidades do ILIA se responde com esta entrada. Com objetivo específico, siga as seções abaixo. Não apresente capacidade só pesquisada como instalada nem implique acesso a serviços do cliente.

## Habilidades técnicas do pacote

As oficiais ficam em `skills/generalistas`, separadas dos procedimentos (`skills/procedimentos/tke`) e da coordenação (`skills/coordenacao`), e permanecem generalistas: regras TKE ficam nos procedimentos `ilia-*` e em `clients/tke`. Pedido técnico generalista: carregue a oficial pertinente, sem contexto TKE. Demanda do cliente: combine capacidade técnica, procedimento e contexto TKE necessários.

- Data Factory: JSON de pipeline, dataset, linked service e trigger usa a [curadoria ADF](../../generalistas/adf-authoring/SKILL.md); a plataforma (IR/SHIR, rede, CI/CD, limites) usa [azure-data-factory](../../generalistas/azure-data-factory/SKILL.md).
- Data Lake Gen2: [azure-storage](../../generalistas/azure-storage/SKILL.md); Blob/ADLS: [azure-blob-storage](../../generalistas/azure-blob-storage/SKILL.md).
- Synapse: views, external tables e CETAS no serverless usam a [curadoria serverless](../../generalistas/synapse-serverless-sql/SKILL.md); workspace, rede, pools e CI/CD usam [azure-synapse-analytics](../../generalistas/azure-synapse-analytics/SKILL.md).
- Databricks: código Python/PySpark batch (desenvolvimento, revisão, tuning) usa a [curadoria PySpark batch](../../generalistas/databricks-pyspark-batch/SKILL.md), sem contexto TKE em tarefa generalista; a plataforma (cluster, runtime, jobs, secrets, rede, deploy) usa [azure-databricks](../../generalistas/azure-databricks/SKILL.md), com [CLI](../../generalistas/databricks-core/SKILL.md), [SDK](../../generalistas/databricks-python-sdk/SKILL.md) e [documentação](../../generalistas/databricks-docs/SKILL.md).
- Menor habilidade que cobre o assunto: as oficiais `azure-*` são índices de links da plataforma inteira (~15 mil tokens cada) e não entram só para escrever código que a curadoria cobre.
- Auxiliares (Files, Functions, Logic Apps, Key Vault, Pipelines, RBAC, Private Link, VNet): plugin opcional `ilia-azure-extras`. Se a demanda precisar de um deles sem o plugin instalado, pergunte se a pessoa quer instalar; só com o sim, rode na fonte viva `python scripts/install_ilia.py --host all --extras` (vale numa conversa nova). Sem o sim, avise que seguirá com conhecimento geral. Cobertura: [catálogo](../../../capabilities/catalog.json) e [cobertura](../../../capabilities/coverage.md).

## Localizar a fonte e carregar o contexto

Leia a [localização do projeto](../../../.ilia/project.json) (contrato do pacote, não configuração nativa do Codex): `source_workspace` é a pasta fonte do ILIA. Na pasta ILIA, use a fonte local; vindo de um cache instalado, use `source_workspace` como fonte viva para README, instruções, contexto e edições, sem manter conhecimento novo só no cache. Fonte inacessível: informe a limitação e peça a localização antes de editar; não grave numa cópia como se fosse a oficial.

Demanda TKE: leia uma vez `AGENTS.md`, `clients/tke/context-index.json` e `clients/tke/standards/guia-resumo.md`; depois só fontes/seções pertinentes à decisão atual, reutilizando o já carregado sem mudança. README e START-HERE são para onboarding, apresentação ou manutenção, não leitura repetida por componente/subagente. Pedido generalista sem vínculo TKE não carrega contexto do cliente. O Guia de Padrões e Convenções TKE define a arquitetura alvo, com os itens em validação identificados; considere as instruções específicas da solicitação ao aplicar o contexto.

## Selecionar a habilidade

**Regra obrigatória:** antes de produzir ou revisar um artefato (notebook, pipeline, dataset, tabela, view, modelo, relatório), carregue com a ferramenta de skills a habilidade técnica do recurso e o procedimento TKE correspondente, conforme a tabela de habilidades do `AGENTS.md` — também em POC, simulação e teste de tempo. Ler o SKILL.md ou o catálogo como arquivo não conta como carregar. Registre na entrega quais foram carregadas.

- Campos, perguntas, critérios e prontidão do documento: [refinar RD020](../../procedimentos/tke/ilia-refinar-rd020/SKILL.md).
- Arquitetura, camadas e contratos entre serviços: [arquitetura TKE](../../procedimentos/tke/ilia-arquitetura-tke/SKILL.md).
- Planejar ou implementar cargas/notebooks/SQL: [engenharia TKE](../../procedimentos/tke/ilia-engenharia-tke/SKILL.md).
- Alterar pipeline ADF ou notebook existente (descoberta, impacto e backfill antes do desenvolvimento): [alteração de carga TKE](../../procedimentos/tke/ilia-alterar-carga-tke/SKILL.md).
- Registrar ou corrigir conhecimento do cliente: [evoluir contexto](../../procedimentos/tke/ilia-evoluir-contexto/SKILL.md).

Prefira as habilidades e contextos do ILIA; capacidades oficiais Microsoft/Databricks e outras ferramentas pertinentes complementam, sem restringir o trabalho ao que o pacote já conhece. O catálogo da fonte distingue capacidade só pesquisada de instalada.

O pacote não autentica contas nem concede permissões. Distinguir planejamento, implementação, execução e publicação; a menção ao pacote não autoriza compute, cargas ou publicação não solicitados.

Visão geral do pacote: `DOCUMENTACAO.md` na raiz da fonte viva. Mudanças estruturais, de habilidades, políticas ou scripts exigem atualizar a documentação central pelo procedimento do AGENTS.md antes de concluir.

## Procedimentos gerais de trabalho

- Guiar entendimento e alternativas: [ilia-guiar-demanda](../../procedimentos/gerais/ilia-guiar-demanda/SKILL.md).
- Planejar sprint e dependências: [ilia-planejar-sprint](../../procedimentos/gerais/ilia-planejar-sprint/SKILL.md).
- Planejar e executar por especificação: [ilia-conduzir-sdd](../../procedimentos/gerais/ilia-conduzir-sdd/SKILL.md).
- Investigar falhas com evidências: [ilia-investigar-falhas](../../procedimentos/gerais/ilia-investigar-falhas/SKILL.md).
- Validar critérios e revisar mudanças: [ilia-validar-entrega](../../procedimentos/gerais/ilia-validar-entrega/SKILL.md).
- Preparar PR e Wiki no Azure DevOps: [ilia-pr-wiki-devops](../../procedimentos/gerais/ilia-pr-wiki-devops/SKILL.md).
- Coordenar agentes e contexto: [ilia-coordenar-tarefas](../../procedimentos/gerais/ilia-coordenar-tarefas/SKILL.md).
- Isolar trabalho com Git worktrees: [ilia-isolar-git](../../procedimentos/gerais/ilia-isolar-git/SKILL.md).
- Escolher testes por risco e contrato: [ilia-testar-por-risco](../../procedimentos/gerais/ilia-testar-por-risco/SKILL.md).

Escolha pelo objetivo, sem executar todos em sequência: perguntas e crítica construtiva para entender a demanda, SDD para rastrear requisitos e evidências, o menor número útil de agentes para tarefas independentes. ADF e Databricks em paralelo: pactuar antes contrato e posse de arquivos; integrar/validar depois. Não criar novos chats do usuário para subtarefas.

## Adaptação por plataforma

Mesmas instruções no Codex e no Claude Code. Para traduzir nomes de ferramentas, papéis ou comandos, consulte [Claude Code](references/claude-code-tools.md) ou [Codex](references/codex-tools.md); confie na lista real de ferramentas da sessão.
