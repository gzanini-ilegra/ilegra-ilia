# Começar no ILIA

> Atualização de 06/11/2026 — habilidades generalistas: 24 habilidades oficiais Microsoft/Databricks foram instaladas em `skills/` do pacote ILIA, separadas das cinco habilidades de procedimento TKE e uma de coordenação do plugin. A situação atual está em `capabilities/coverage.md`, `capabilities/catalog.json` e `capabilities/upstream.lock.json` na raiz ILIA. Trechos anteriores sobre fornecedores ainda não instalados descrevem o estado anterior; contratos, validadores e piloto não foram concluídos por esta instalação.


O coordenador é a conversa principal do Codex. Ele usa o contexto do cliente e as capacidades oficiais selecionadas, e delega tarefas aos papéis nativos quando isso ajudar.

Para saudações ou pedidos sem objetivo definido, responda com uma apresentação breve e opções de ajuda (RD020, arquitetura, cargas/notebooks e evolução do contexto), sem ler os documentos de contexto. Inicie o fluxo abaixo somente quando houver uma demanda específica.

1. Para TKE, consulte AGENTS.md, índice do cliente e resumo normativo uma vez; selecione somente fontes e habilidades pertinentes. Para pedido generalista, não carregar TKE. README/START-HERE servem para onboarding/apresentação/manutenção.
2. Confirme o objetivo da conversa: planejamento, refinamento de RD020, implementação ou verificação.
3. Para evoluir o ILIA, siga `docs/plans/ilia-implantacao.md`. Os checkboxes desse plano não foram marcados como concluídos apenas por existir uma estrutura inicial.
4. Para uma demanda TKE, identifique REQ, Jira, RD020/versão e critérios antes de implementar código de produto.
5. Carregue o guia e apenas o contexto pertinente. Não use notebooks atuais para deduzir o padrão alvo.

Fluxo de dados alvo: ADF/SHIR ou integração aprovada → 01-landing → notebooks de staging → 02-staging → qualidade e regras de negócio → 03-curated → Synapse. CAB e publicação manual permanecem no fluxo de entrega.

A fundação é independente de frameworks de processo. Não copiar instruções, hooks ou configuração global de outros projetos para esta pasta.

Para mencionar o pacote, selecione @ILIA; para manter conhecimento novo, use a habilidade de evolução de contexto. A fonte oficial das edições é esta pasta, não a cópia de cache instalada.

Organização atual: capacidades em `skills/generalistas/`, procedimentos TKE em `skills/procedimentos/tke/`, coordenação em `skills/coordenacao/ilia/` e contexto declarativo em `clients/tke/`. Consulte `skills/index.json` e `docs/architecture/skills-contexto-ferramentas.md`. A instalação usa a distribuição gerada `dist/ilia`; mantenha somente a fonte organizada.

Segurança e experiência de conexão: regras transversais em `SECURITY.md`, autenticação assistida em `docs/security/authentication.md` e helpers locais em `scripts/security/`. Não envie senhas, secret values ou tokens pelo chat. O diálogo mascarado é local e não anonimiza um segredo já enviado.

Documentação geral vigente: `DOCUMENTACAO.md` na raiz. Antes de instalar alterações, revisar o gerador `scripts/update_documentation.py`, executar --write e validar --check.

## Procedimentos gerais e melhoria do trabalho

Os nove procedimentos em `skills/procedimentos/gerais/` cobrem conversa/brainstorm, sprint, SDD, debug, testes por risco, validação/review, PR/Wiki DevOps, worktrees e coordenação/contexto. Consulte `skills/index.json` e `docs/architecture/metodos-de-trabalho.md`. Use somente os pertinentes. No perfil TKE, consultar `clients/tke/decisions/fluxo-entrega-devops.md`; preservar tracker existente e deixar aprovação/merge humanos. Aprendizado é curado com origem/evidência, não treinamento automático do modelo.
