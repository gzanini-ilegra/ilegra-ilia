# Habilidades generalistas instaladas

Instalação local verificada em 06/11/2026. Escopo do plugin: `skills/` do pacote ILIA.
Os 24 pontos de entrada SKILL.md são arquivos oficiais preservados byte a byte, com referências,
exemplos e licenças. Não contêm contexto TKE. O catálogo registra caminho, origem, revisão e limites;
o lock registra os hashes de todos os arquivos upstream. Os 5 procedimentos TKE e a coordenação continuam separados em `skills/procedimentos/tke/` e `skills/coordenacao/`; as 24 habilidades oficiais estão em `skills/generalistas/`.

| Recurso | Habilidades instaladas |
|---|---|
| Data Factory e SHIR | azure-data-factory (plataforma); curadoria ILIA adf-authoring (JSON dos artefatos) |
| Data Lake Gen2, Blob e Azure Files | azure-storage, azure-blob-storage, azure-files |
| Databricks e notebooks | azure-databricks, databricks-core, databricks-docs, databricks-python-sdk; curadoria ILIA databricks-pyspark-batch |
| SQL, governança e Spark streaming Databricks | databricks-dbsql, databricks-unity-catalog, databricks-spark-structured-streaming |
| Synapse | azure-synapse-analytics (plataforma); curadoria ILIA synapse-serverless-sql (views e external tables serverless) |
| Function App e Logic Apps | azure-functions, azure-logic-apps |
| Segredos e permissões | azure-key-vault, azure-rbac |
| Rede privada | azure-virtual-network, azure-private-link |
| Azure DevOps, Git e CI/CD | azure-devops, azure-repos, azure-pipelines |

## Origem e seleção

- MicrosoftDocs/Agent-Skills: conhecimento detalhado dos serviços Azure e índices Microsoft Learn.
- microsoft/azure-skills: azure-storage, com CLI/SDK e referências de Data Lake Gen2; complementa o índice detalhado Blob/Files, sem instalar o restante do pacote Azure.
- databricks/databricks-agent-skills: variante oficial Codex das seis habilidades selecionadas.

## Verificação e limites

- 24 habilidades, 203 arquivos upstream conferidos por SHA-256 (inclui common e quatro referências de apoio).
- Frontmatter, nomes únicos, referências necessárias e integridade dos arquivos verificados localmente.
- Os links `security.md` no texto de exemplo do template Microsoft não são dependências reais; as categorias usam intervalos de linhas no próprio SKILL.md.
- Links opcionais para outras habilidades Databricks (ML, Vector Search, Jobs etc.) permanecem documentados como não instalados no relatório. As referências técnicas requeridas de Lakebase e pipelines foram copiadas como documentos, sem habilitar esses produtos como habilidades.
- Databricks CLI v1.22.1 confirmado por consulta de versão. Azure CLI está no PATH; operações Azure e estado de autenticação não foram testados.
- As habilidades são distribuídas e descobertas pelo plugin `ilia@ilia-local`, versão 0.3.0. Conversas já abertas podem conservar o catálogo anterior.
- Microsoft Learn MCP e Azure MCP não foram configurados. As habilidades Microsoft usam consulta web/CLI/SDK quando a ferramenta preferida não estiver disponível; referências upstream não foram reescritas.
- consumo a jusante: modelos e relatórios têm habilidades oficiais instaladas. Administração de Dataflows Gen1, apps/audiências e gateways ainda exige documentação/API oficial por operação. A habilidade Gen2 de Fabric não foi usada como substituta de Gen1.
- Ferramentas de autoria consumo a jusante/SDKs são pré-requisitos por operação; sua instalação não está implícita na instalação dos documentos das habilidades.
- Nenhum login, carga, compute, refresh, publicação ou mudança em recurso cloud foi executado.
- Instalar Unity Catalog como conhecimento generalista não aprova sua adoção TKE; Jobs/Lakeflow não substituem ADF no fluxo do cliente.

Organização atual: capacidades em `skills/generalistas/`, procedimentos TKE em `skills/procedimentos/tke/`, coordenação em `skills/coordenacao/ilia/` e contexto declarativo em `clients/tke/`. Consulte `skills/index.json` e `docs/architecture/skills-contexto-ferramentas.md`. A instalação usa a distribuição gerada `dist/ilia`; mantenha somente a fonte organizada.

## Evolução 0.5.0

40 habilidades: 24 capacidades oficiais, 1 método comunitário Superpowers/MIT, 9 procedimentos gerais ILIA, 5 procedimentos TKE e 1 coordenação. As descrições anteriores de 24 se referem à admissão inicial dos fornecedores. Papéis foram aprimorados; contexto TKE registra Azure Repos/Wiki e PR com aprovação humana. Consulte DOCUMENTACAO.md e methods-admission.md nesta pasta.

## Atualizacao 0.5.2 — PySpark batch

41 habilidades: adicionada `databricks-pyspark-batch` em `skills/generalistas/`, categoria `generalista_curada`. Curadoria propria do ILIA baseada em documentacao e repositorios oficiais Apache Spark, Python, Databricks e Delta Lake; nao e skill oficial upstream. Cobre custo de leitura/shuffle, gravacao seletiva, retencao e testes. Fontes e limites ficam na skill. Nenhum runtime ou recurso cloud instalado. As contagens anteriores descrevem versoes historicas.

## Atualização (não publicada) — curadorias ADF e Synapse serverless

45 habilidades: adicionadas `adf-authoring` e `synapse-serverless-sql` em `skills/generalistas/`, categoria `generalista_curada`, pelo processo de `capabilities/admission.md` (curadoria local, sem cópia, instalação ou execução de upstream). Síntese própria do ILIA a partir da documentação oficial Microsoft Learn de Data Factory e Synapse serverless SQL, verificada em 13/11/2026; não são skills oficiais upstream. `adf-authoring` cobre o JSON de pipeline, dataset, linked service, trigger, Copy activity e Databricks Notebook activity com parâmetros, retry/timeout e falha propagada. `synapse-serverless-sql` cobre views sobre Delta/Parquet com OPENROWSET, external tables Parquet, credenciais, tipos e custo. Os índices oficiais `azure-data-factory` e `azure-synapse-analytics` ficam para a plataforma (IR/SHIR, rede, CI/CD, limites; workspace, pools dedicados). Fontes e pontos não confirmados ficam em `references/sources.md` de cada skill. Nenhum recurso cloud foi acessado.
