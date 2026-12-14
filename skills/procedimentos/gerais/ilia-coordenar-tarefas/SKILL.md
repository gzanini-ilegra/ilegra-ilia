---
name: ilia-coordenar-tarefas
description: "Avalie complexidade, selecione contexto mínimo e coordene tarefas independentes em agentes/subagentes quando houver benefício. Use para ADF mais notebooks, múltiplos componentes ou trabalho complexo; não promete redução fixa de tokens."
---

# Coordenar agentes e contexto

Leia a [política de segurança](../../../../SECURITY.md) antes de credenciais/operações externas. Para manutenção e contexto do cliente, localize a fonte viva em [project.json](../../../../.ilia/project.json). Pedidos apenas locais/documentais não exigem login.

Escolha a menor execução suficiente: tarefa simples/local em uma conversa; mudança localizada com revisão focada; múltiplos componentes com contrato e etapas; alto risco com plano/evidência/revisão proporcionais. Não afirmar economia de tokens sem telemetria comparável (por exemplo `/usage` e `/context` no Claude Code). A plataforma define ferramentas, slots e budgets efetivos; o Codex segue o roteamento abaixo, e no Claude Code o modelo de cada papel vem de `.claude-plugin/agent-models.json` (padrão econômico, editável).

Carregue progressivamente: intenção e índices → SKILL.md pertinente → só as referências/seções necessárias. Não reler arquivos já carregados sem mudança ou dúvida concreta. Evite dumps de logs, todo o lake, todos os documentos do cliente e histórico integral em cada agente. Procure primeiro fatos disponíveis em fontes autorizadas antes de perguntar ao usuário; retenha ponteiros/revisões e um resumo de decisões em vez de copiar documentos inteiros. Um resumo não pode omitir critério crítico, incerteza, limite de identidade ou regra de segurança.

Paralelizar quando existirem pelo menos duas tarefas independentes com ganho real de tempo. Planejar contrato comum primeiro. Cada delegação recebe objetivo, cliente/REQ/RD020 quando aplicáveis, inputs/revisões, arquivos exclusivos de escrita, recursos/ambiente permitidos, critérios, saída e condição de parada. Incluir apenas o contexto de que ela precisa; confirmar leitura das fontes obrigatórias. Use ferramentas nativas de subagentes quando disponíveis, não crie novos chats da pessoa para subtarefas.

Um arquivo tem um escritor por vez, mesmo em workspace compartilhado. Dependências ou mesma configuração exigem sequência ou integrador único. Worktree isola arquivos/branches, não credenciais, QA, mounts ou compute. Reservar também recursos remotos compartilhados; nenhum agente ganha autorização cloud por ser delegado. Limitar a equipe ao menor número útil, respeitando slots do host e custo de coordenação.

Exemplo ADF + Databricks: definir parâmetros, schema/path, run_id, tratamento de falhas e critérios; agente A escreve somente artefatos ADF, agente B somente notebooks; coordenador mantém o contrato comum e integra. Integração e teste de ponta a ponta acontecem após os componentes compatíveis, não em paralelo por presunção. Se ambos precisam alterar o mesmo contrato, atribuí-lo a um integrador ou serializar.

Numa alteração de carga existente, a descoberta vem antes da divisão: um agente (ou o coordenador) faz o preflight de acesso, lê pipeline, notebooks, config e consumidores, confere a origem e fecha a matriz de impacto e a decisão de backfill. Só com esse retrato os componentes são delegados; quem implementa recebe o retrato atual, o impacto e a decisão de backfill como contexto obrigatório. Em demanda TKE, o procedimento é `ilia-alterar-carga-tke`.

Peça respostas curtas com status, artefatos/commit, evidência, decisões, falhas e dependências, sem transcrever tudo. Cancele trabalho duplicado/obsoleto quando o escopo mudar e consolide os resultados. Não manter agentes gerando material sem uso. Para retomada, registre o próximo passo e os limites em handoff curto; aprendizados confirmados vão à fonte adequada. Nunca propagar segredos ou logs completos para agentes.

Um contrato de delegação é instrução de coordenação, não uma barreira IAM ou interceptador de comandos. Sem suporte a subagentes, execute as mesmas tarefas em sequência e diga essa limitação. Registre evidências suficientes mesmo no modo econômico: não trocar correção/segurança por um resumo enganoso.

Referência instalada para domínios independentes: [dispatching-parallel-agents](../../../generalistas/dispatching-parallel-agents/SKILL.md), Superpowers/MIT. Carregar só quando a divisão realmente se justificar. Paralelismo costuma aumentar tokens totais para trabalho equivalente; seu benefício principal pode ser tempo e menor ruído no contexto principal. Preferir um agente em tarefas pequenas. O host pode limitar o catálogo inicial: use o índice para localizar o necessário, não carregar todas as skills.

## Roteamento no Codex

O chat principal coordena com o modelo da sessão. Retenha nele o objetivo, as decisões, o RD020 vigente e os critérios de aceite. Delegue buscas extensas e checagens bem delimitadas quando houver ganho. Peça um resumo com fontes e pendências em vez de logs brutos. A revisão independente pode vir depois da implementação, mesmo quando o trabalho é sequencial.

| Tarefa | Papel | Modelo e esforço |
|---|---|---|
| Inventário, extração ou conferência objetiva de evidências | analista_demanda ou validador_qualidade | gpt-6-luna, high |
| Refinamento ambíguo ou validação com vários cenários | analista_demanda ou validador_qualidade | gpt-6.1-sol, medium |
| Contrato de integração | arquiteto_integracao | gpt-6.1-sol, medium no perfil |
| Implementação de carga | engenheiro_dados | gpt-6.1-sol, medium no perfil |
| Revisão técnica independente do diff | revisor_tecnico | gpt-6.1-sol, high no perfil |
| Preencher Word a partir de requisitos definidos ou conferir layout | Subagente com instruções de documentação ou validação visual | gpt-6.1-terra, medium |
| Resolver evidências conflitantes ou analisar decisão crítica de arquitetura ou produção | Subagente com as instruções do papel pertinente e foco na decisão | gpt-6-astra, high |

Use o perfil nativo pelo nome quando estiver disponível. Para os perfis flexíveis, passe o modelo e o esforço ao delegar. Para Terra e Astra, use um subagente com as instruções do papel pertinente quando o perfil nativo fixa outro modelo. As opções fixadas no TOML do perfil prevalecem sobre as opções da delegação. Se o host não carregar o perfil, use um subagente com o recorte das instruções e o modelo disponível. Se a ferramenta ou o modelo faltar, use o modelo da sessão ou trabalhe em sequência e informe a limitação. O Claude Code continua usando seu mapa de modelos próprio.

Na devolutiva, registre o papel executado, o modelo efetivo quando o host o expuser, as evidências e a cobertura pendente. Se só houver o modelo solicitado, identifique-o como solicitado. O coordenador confere os resultados, integra as mudanças e verifica os critérios. Permissões, publicação e aceite humano seguem o fluxo da demanda.

Para trabalho concorrente sustentado, use o [registro de delegação e posse](references/delegacao.md). Ele controla atribuições e pendências do coordenador; não é um lock remoto nem substitui acordo de uso de QA.
