---
name: ilia-planejar-sprint
description: "Prepare planejamento de sprint a partir de backlog e capacidade reais, com objetivo, dependências, fatias entregáveis e critérios. Use para planejar/replanejar trabalho; não pressupõe que o backlog esteja em Azure Boards."
---

# Planejar sprint e dependências

[Política de segurança](../../../../SECURITY.md) antes de credenciais/operações externas; pedido local/documental não exige login. Manutenção e contexto do cliente: fonte viva em [project.json](../../../../.ilia/project.json).

Confirme objetivo da sprint, intervalo, fonte do backlog, prioridade conhecida e disponibilidade da equipe. Reutilize informações já existentes. Azure Repos/Wiki não implicam que Jira/REQ foi substituído por Azure Boards. Não criar ou mover tickets nem alterar iterações apenas por preparar um plano.

Classifique itens por resultado esperado e prontidão: pronto para execução, precisa de refinamento ou depende de acesso/decisão. Relacione cada item ao RD020/critério quando aplicável. Separe descoberta técnica de implementação se a incerteza impede estimar. Fatias devem entregar comportamento verificável de ponta a ponta; evite distribuir serviços sem explicitar integração.

Use capacidade informada, folgas e compromissos reais. Horas e story points não são a mesma unidade; não converter pontos em horas arbitrariamente nem prometer prazo ou pessoa responsável sem confirmação. Caso falte capacidade, apresentar cenários e premissas em vez de uma previsão precisa inventada. Reservas para suporte, QA e integração devem ser explícitas e justificadas pela equipe.

Mapeie dependências técnicas e humanas, caminhos críticos, coordenação de arquivos/ambientes compartilhados e sequência de validação. Para ADF + notebook, definir parâmetros/schema/paths antes de dividir a implementação. Execute tarefas independentes em paralelo somente se isso reduzir o caminho crítico sem duplicar contexto ou criar disputa.

Entregue objetivo, proposta de itens por prioridade, resultado/aceite de cada fatia, dependências, capacidade usada e perguntas pendentes. Se houver ferramenta autorizada e pedido para atualizar o backlog, use a plataforma real da equipe e confirme IDs/iterações antes das escritas. Plano proposto não é compromisso aprovado, e planejamento não comprova execução.
