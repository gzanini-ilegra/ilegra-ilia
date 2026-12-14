---
name: ilia-isolar-git
description: "Prepare isolamento Git por branch/worktree para mudanças concorrentes sem perder alterações locais. Use quando separar tarefas ou preservar a árvore atual for útil; não cria worktree para toda edição pequena."
---

# Isolar trabalho com Git worktrees

[Política de segurança](../../../../SECURITY.md) antes de credenciais/operações externas; pedido local/documental não exige login. Manutenção e contexto do cliente: fonte viva em [project.json](../../../../.ilia/project.json).

Verifique repo correto, remotes sem credenciais, git status e git worktree list antes de mudar a árvore. Preserve alterações existentes, inclusive de outras pessoas/agentes. Não inicializar um repo diferente, renomear remotes ou trocar branch por adivinhação. Não usar reset --hard, clean -fd, stash oculto, force-push ou checkout que descarte trabalho como limpeza.

Escolha branch base e caminho do worktree a partir da tarefa/convenção. Para caminho interno ao repo, confirme regras de ignore; para externo, confirme o destino permitido no workspace. Em Windows, resolver caminhos absolutos e validar origem/destino antes de qualquer move ou remoção recursiva. Worktree vinculado compartilha histórico Git; não é um clone independente nem isolamento de contas.

Branch novo parte sempre do branch base atual (no repo do ADF TKE, o `main`); nunca `--orphan` nem commit sem pai criado por API. Depois de criar, confira o pai do primeiro commit e o diff contra a base antes de qualquer PR.

Quando necessário e autorizado para o trabalho, criar branch/worktree com git worktree add no caminho confirmado. Não reutilizar uma branch já ocupada sem entender a situação. Registrar tarefa → branch → worktree → arquivos sob responsabilidade. Instalar dependências somente se necessárias e delimitadas ao projeto; não copiar arquivos .env/caches de credencial para preencher o novo diretório.

Verifique o estado inicial e rode somente checks úteis ao componente afetado. Worktrees não resolvem disputas em ADF compartilhado, cluster ou storage: separar os recursos de QA e o escopo operacional. Se as tarefas forem pequenas e não disputarem arquivos, um único workspace com posse explícita pode ser suficiente.

Integre somente commits/diffs revisados no fluxo da entrega, resolvendo conflitos a partir dos contratos e critérios. Não fazer merge para a branch protegida no lugar do humano. Antes de remover worktree, conferir conteúdo não commitado e trabalho de terceiros, garantir que nada será perdido e verificar o alvo absoluto. Usar o mecanismo Git apropriado; nunca remover diretórios de forma calculada e sem inspeção. Se não for seguro limpar, deixar o estado e informar o caminho/pendência.
