---
name: ilia-tke
description: Aplique os padrões de engenharia de dados da TKE em RD020, SDD, Azure Data Factory, Databricks, Synapse, Azure Repos e Wiki.
---

# ILIA para engenharia de dados da TKE

Leia o [perfil de engenharia](references/perfil-engenharia.md) e identifique a fase da demanda. Use as habilidades técnicas e de entrega da ILIA disponíveis no projeto. Consulte o guia oficial pelo canal interno quando uma decisão exigir a redação original ou informação específica do ambiente.

- Para carga nova, use ilia-refinar-rd020 e ilia-conduzir-sdd com os critérios e convenções do perfil.
- Para alteração, faça a descoberta do estado atual, demonstre a menor mudança que cobre os critérios e obtenha a decisão de backfill antes da implementação.
- Para ADF, Databricks ou Synapse, carregue as habilidades específicas do componente e preserve o contrato entre as camadas.
- Para PR e Wiki, use ilia-pr-wiki-devops e siga as etapas de aprovação da TKE no perfil.

Mantenha explícita a diferença entre padrão alvo, evidência do ambiente e proposta. Registre pendências com a pergunta, o responsável e o impacto na próxima etapa.
