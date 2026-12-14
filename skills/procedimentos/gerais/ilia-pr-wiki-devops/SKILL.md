---
name: ilia-pr-wiki-devops
description: "Prepare entrega em Git/Azure Repos: PR simples, evidências e documentação de pipelines no Wiki. Use para abrir/atualizar PR ou escrever documentação; aprovação e merge permanecem humanos."
---

# Preparar PR e Wiki no Azure DevOps

[Política de segurança](../../../../SECURITY.md) antes de credenciais/operações externas; pedido local/documental não exige login. Manutenção e contexto do cliente: fonte viva em [project.json](../../../../.ilia/project.json).

Leia o template de PR e as convenções reais do repo. Confirme organização/projeto/repo, branch de origem/destino e vínculo com REQ/RD020/chamado. Use Azure Repos, não gh/GitHub Actions como destino TKE. Isso não altera automaticamente o sistema de chamados: preserve Jira/REQ onde aplicável. Repo remoto e autenticação precisam ser comprovados antes da operação, sem expor credenciais.

Branch novo nasce do branch de destino atual (no ADF TKE, sempre do `main`); nunca branch órfão. Pela API de pushes do Azure DevOps, o primeiro commit leva `parents` com o commit atual do destino; no repo do ADF TKE use só `scripts/devops/adf_branch.py`. Antes de abrir o PR, comprove que o pai do commit é o destino e que o diff contra ele traz só os arquivos da tarefa, sem exclusões não pedidas; se falhar, não abra o PR.

Antes de criar PR, confira git status, diff e commits para incluir apenas o escopo autorizado e preservar trabalho alheio. Verifique PR existente para a mesma entrega/branch antes de duplicar. Não executar merge, vote de aprovação, auto-complete, bypass de política, force-push ou exclusão de branch como consequência de abrir PR. O padrão TKE é revisão/aprovação humana. Não inventar nomes de revisores.

Escreva para uma pessoa que não acompanhou o chat. Título: ação e resultado. Corpo: problema concreto, comportamento depois da mudança, validação realmente feita e limites/riscos materiais. Um exemplo antes/depois ajuda quando explica o efeito. Use português simples salvo template/equipe exigir outra língua; RD020 em inglês não impõe inglês a todos os artefatos. Não listar o histórico da conversa, alternativas abandonadas irrelevantes, dezenas de detalhes mecânicos ou declarações de sucesso sem evidência.

Use o [roteiro de PR e Wiki](references/pr-wiki.md) para o conteúdo mínimo e adaptação ao tamanho da alteração. Documentar a pipeline no Wiki inclui propósito, origem/destino, parâmetros sem segredos, dependências, estratégia de carga, qualidade, observabilidade, reexecução, rollback/limites e evidência. Distinguir pipeline ADF de pipeline CI/CD. Marcar configurações desconhecidas, não preencher com exemplo fingindo ser fato.

Confirme se o Wiki é publicado de código ou Wiki de projeto. No Wiki de código, preparar Markdown na pasta/branch existente junto ao fluxo de PR. No Wiki de projeto, o repo e o versionamento são próprios; preparar primeiro texto revisável, preservar .order/anexos e usar versão/ETag atual ao atualizar página. Conflito de versão exige reler e conciliar, não sobrescrever outra pessoa. Não criar um novo Wiki ou mudar a estratégia de hospedagem só para documentar uma entrega.

Quando a tarefa autorizar abertura de PR e as ferramentas/acessos estiverem disponíveis, abra-o e confirme ID/URL, branches e estado; não pare num texto genérico de exemplo. Se apenas pediu um rascunho, mantenha local. Atualização externa do Wiki segue o escopo autorizado e não é consequência implícita de planejar uma página. Sem acesso, entregue arquivos prontos e a pendência exata; não declare PR/página publicados.

Feche a entrega com commit, PR, evidências e situação do Wiki (rascunho, incluído no PR ou publicado), mais pendências humanas. Consultar só a habilidade oficial da operação em curso (azure-repos para PR e branch policy, azure-pipelines para CI, azure-devops para Wiki e projeto), não as três; verificar CLI/REST suportados no host (Services versus Server). Não presumir que az login garante acesso Git/Wiki.
