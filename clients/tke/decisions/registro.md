# Decisões TKE


O guia v1.0 foi selecionado pelo usuário como padrão da arquitetura alvo em 05/11/2026. O desenho inclui consumo a jusante e Data Quality. Skills gerais devem priorizar fontes oficiais Microsoft e Databricks.

Decisões para resolver antes da operação correspondente: implementação de UC/external location, contrato de consumo Delta ou materialização Parquet, cluster e QA autorizados, repositórios de implantação, fonte e massa de teste, identidades BI e contrato de refresh. Não é necessário resolver todos esses itens para refinar um RD020 ou organizar o projeto.

Fluxo de desenvolvimento declarado pelo usuário: [Git, PR e Wiki Azure DevOps](fluxo-entrega-devops.md), em 06/11/2026.

Papel do ADF declarado pelo usuário: [ADF só traz o dado para o lake; o tratamento é no Databricks](adf-somente-ingestao.md), em 09/11/2026. Para seguir outro caminho, é preciso justificativa documentada no RD020, no PR e no Wiki.

Alteração de carga declarada pelo usuário: [alteração começa pela descoberta do que já existe](alteracao-de-carga.md), em 10/11/2026. Nova demanda segue o guia; alteração passa por preflight de acesso, leitura do que existe, conferência da origem, hipóteses, impacto e decisão de backfill antes de desenvolver.

Branch no ADF declarado pelo usuário: [todo desenvolvimento no ADF abre branch a partir da main](branch-adf-a-partir-da-main.md), em 13/11/2026, depois do PR 1440 com commit sem pai. Criar branch e commit só por `scripts/devops/adf_branch.py`, que confere pai e diff antes do PR.
