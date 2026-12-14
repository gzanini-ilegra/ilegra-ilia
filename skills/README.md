# Organização das habilidades do ILIA

- `generalistas/`: 24 habilidades técnicas oficiais Microsoft/Databricks e o método comunitário dispatching-parallel-agents (MIT), com origem identificada.
- `procedimentos/tke/`: 5 habilidades de trabalho TKE (refinamento, arquitetura, engenharia e manutenção do conhecimento).
- `coordenacao/ilia/`: entrada que seleciona capacidades, procedimentos e contexto necessários.
- `common/`: documentos compartilhados das habilidades consumo a jusante, preservados do fornecedor.
- `index.json`: mapa dos 40 pontos de entrada na fonte e na distribuição.

Contexto declarativo do cliente fica em `clients/tke/`, fora desta pasta: arquitetura, padrões, glossário, decisões, configuração não secreta e documentos-fonte. Skill ensina um procedimento; contexto informa fatos e regras aplicáveis. Uma skill pode ser específica de cliente e continua sendo skill quando define uma tarefa repetível.

O instalador gera `dist/ilia` com o layout plano exigido pelo formato portátil de plugins. Essa cópia é gerada automaticamente, não é fonte de manutenção. Os arquivos oficiais permanecem idênticos; referências das habilidades próprias e catálogos são traduzidos durante o build.

## Procedimentos gerais e melhoria do trabalho

Os nove procedimentos em `skills/procedimentos/gerais/` cobrem conversa/brainstorm, sprint, SDD, debug, testes por risco, validação/review, PR/Wiki DevOps, worktrees e coordenação/contexto. Consulte `skills/index.json` e `docs/architecture/metodos-de-trabalho.md`. Use somente os pertinentes. No perfil TKE, consultar `clients/tke/decisions/fluxo-entrega-devops.md`; preservar tracker existente e deixar aprovação/merge humanos. Aprendizado é curado com origem/evidência, não treinamento automático do modelo.

## Atualizacao 0.5.2 — PySpark batch

41 habilidades: adicionada `databricks-pyspark-batch` em `skills/generalistas/`, categoria `generalista_curada`. Curadoria propria do ILIA baseada em documentacao e repositorios oficiais Apache Spark, Python, Databricks e Delta Lake; nao e skill oficial upstream. Cobre custo de leitura/shuffle, gravacao seletiva, retencao e testes. Fontes e limites ficam na skill. Nenhum runtime ou recurso cloud instalado. As contagens anteriores descrevem versoes historicas.

## Atualização (não publicada) — curadorias ADF e Synapse serverless

45 habilidades: adicionadas `adf-authoring` e `synapse-serverless-sql` em `skills/generalistas/`, categoria `generalista_curada`, pelo processo de `capabilities/admission.md` (curadoria local, sem cópia, instalação ou execução de upstream). Síntese própria do ILIA a partir da documentação oficial Microsoft Learn de Data Factory e Synapse serverless SQL, verificada em 13/11/2026; não são skills oficiais upstream. `adf-authoring` cobre o JSON de pipeline, dataset, linked service, trigger, Copy activity e Databricks Notebook activity com parâmetros, retry/timeout e falha propagada. `synapse-serverless-sql` cobre views sobre Delta/Parquet com OPENROWSET, external tables Parquet, credenciais, tipos e custo. Os índices oficiais `azure-data-factory` e `azure-synapse-analytics` ficam para a plataforma (IR/SHIR, rede, CI/CD, limites; workspace, pools dedicados). Fontes e pontos não confirmados ficam em `references/sources.md` de cada skill. Nenhum recurso cloud foi acessado.
