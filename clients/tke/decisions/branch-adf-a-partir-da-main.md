# Todo desenvolvimento no ADF abre branch a partir da main

Origem: decisão do usuário em 13/11/2026, depois de um incidente. Estado: declarado e em vigor; regra obrigatória para o agente. Escopo: o repositório Git do DataFactory-tk (Azure DevOps `TKE-LATAM / TKE BULA Data Analytics`, branch de colaboração `main`) e qualquer outro repositório de implantação TKE.

## A regra

1. Todo novo desenvolvimento no ADF começa num branch novo criado **a partir do `main` atual**. Não existe branch zerado, órfão ou criado a partir de outro branch de trabalho.
2. O primeiro commit do branch tem como pai o commit atual do `main`. Pela API do Azure DevOps (`pushes`), isso significa sempre passar `parents: [<objectId do main>]`. Commit sem pai cria um histórico novo que contém só os arquivos enviados.
3. Antes de abrir o PR, conferir com evidência:
   - o pai do commit é o `main` de que o branch partiu;
   - o diff do branch contra o `main` contém só os arquivos da tarefa (adicionados ou alterados) e **nenhuma exclusão** não pedida;
   - o branch está 0 commits atrás do `main` no momento da criação.
   Se qualquer conferência falhar, não abrir o PR; corrigir o branch e conferir de novo.
4. Criar branch e commit no repositório do ADF só pelo script `scripts/devops/adf_branch.py`, que faz as três conferências e se recusa a seguir quando uma falha. O hook `guard_git.py` bloqueia chamadas diretas à API de pushes e `--orphan`.
5. Merge, aprovação e auto-complete continuam humanos ([fluxo de entrega](fluxo-entrega-devops.md)).

## Por que

Em 13/11/2026 o agente criou o branch `template_api_rest_padrao` pela API de pushes sem informar o commit pai. O commit nasceu sem histórico e o PR 1440 para o `main` aparecia como excluindo todo o factory, e mesclável sem conflito. O `main` não foi alterado: o PR foi abandonado, o branch recriado a partir do `main` (`443334e0`) e o PR 1441 aberto com 12 arquivos adicionados e nenhum excluído. Completar um PR assim apagaria todas as pipelines, datasets e linked services do repositório de colaboração.
