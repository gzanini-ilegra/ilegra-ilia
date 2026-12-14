# ILIA Arquitetura de agentes para engenharia de dados

> Atualização de 06/11/2026 — habilidades generalistas: 24 habilidades oficiais Microsoft/Databricks foram instaladas em `skills/` do pacote ILIA, separadas das cinco habilidades de procedimento TKE e uma de coordenação do plugin. A situação atual está em `capabilities/coverage.md`, `capabilities/catalog.json` e `capabilities/upstream.lock.json` na raiz ILIA. Trechos anteriores sobre fornecedores ainda não instalados descrevem o estado anterior; contratos, validadores e piloto não foram concluídos por esta instalação.


Data: 05/11/2026. Estado: desenho proposto para revisão. Cliente inicial: TKE. Nome de trabalho: `ILIA`.

Este documento define um novo projeto Codex para conduzir demandas de dados desde o RD020 até a preparação da entrega e sua verificação. As capacidades técnicas gerais serão obtidas preferencialmente de catálogos oficiais Microsoft e Databricks; as informações e regras da TKE ficam separadas. O projeto coordena o desenvolvimento, mas não substitui ADF ou outros mecanismos de execução da plataforma.

Atualização de 06/11/2026: o pacote ILIA 0.1.0 foi instalado localmente, com cinco habilidades de procedimento TKE e uma de coordenação. O catálogo geral de fornecedores permanece separado. Ver [uso e evolução do plugin](../plugin-ilia.md). As etapas operacionais e o piloto continuam conforme o plano.

## 1 Autoridade e decisões de partida

1. A instrução atual do usuário confirma o **Guia de Padrões e Convenções TKE v1.0** como padrão da arquitetura alvo. Implementações atuais do Databricks não serão usadas para deduzir esse padrão.
2. Os trechos que o próprio guia marca como **em validação** continuam exigindo decisão ou teste delimitado. A adoção do guia não comprova que esses componentes já existem ou funcionam.
3. O RD020 aprovado define a demanda; o guia define os padrões técnicos. Uma REQ mantém um RD020, com histórias e entregas vinculadas. Não se cria uma especificação de negócio concorrente.
4. A ampliação para consumo a jusante e Data Quality faz parte do escopo deste novo projeto, conforme a solicitação atual. A exclusão inicial de consumo a jusante no pacote anterior não limita este desenho nem autoriza publicar recursos.
5. Os exemplos dos cinco templates RD020 são exemplos. Nomes, valores financeiros, volumes, fórmulas e prazos desses exemplos não se tornam requisitos reais.
6. A biblioteca geral prioriza repositórios oficiais. Skills próprias devem preencher lacunas de integração ou operacionalizar procedimentos TKE, sem reescrever desnecessariamente o conhecimento dos fornecedores.
7. A primeira versão roda no Codex, em Windows/PowerShell, com CLI/API e ferramentas disponíveis. Não exige um servidor de agentes, Azure AI Foundry, Semantic Kernel, LangGraph, RAG ou um novo recurso Azure.

Decisões de organização, nomes de papéis e nomes de arquivos abaixo são propostas do planejamento, não escolhas corporativas já aprovadas.

## 2 Resultado esperado

O produto deve conseguir receber um RD020, identificar lacunas, preparar perguntas objetivas, mapear a demanda para recursos Azure , produzir um plano técnico rastreável e apoiar a implementação no padrão TKE. Deve preservar a diferença entre desenvolvido, validado, aprovado para CAB, publicado e verificado.

O escopo técnico inclui ADF, SHIR, ADLS Gen2, Databricks, Synapse e dependências necessárias: Azure Files quando aplicável, Logic Apps, Function App, Key Vault, Log Analytics e Azure DevOps. Jira e ServiceNow fazem parte do processo; não são recursos do pipeline de dados.

Fora da primeira versão: execução autônoma de produção; criação de infraestrutura para hospedar agentes; migração da plataforma para Fabric; adoção automática de Jobs, Lakeflow ou Unity Catalog; refatoração de todo o legado; implantação automática de novos gateways ou nós SHIR; exclusão automática de dados.

## 3 Camadas do projeto

| Camada | Conteúdo | Responsabilidade |
|---|---|---|
| Processo | SDD, refinamento, planejamento, revisão e evidências | Define como a demanda avança |
| Agentes | Papéis, entradas, saídas, delegação e consolidação | Distribui trabalho dentro da sessão |
| Capacidades gerais | Skills oficiais e referências técnicas | Ensina o funcionamento dos serviços |
| Contexto do cliente | Negócio, arquitetura, padrões, ambiente e decisões TKE | Define como aplicar as capacidades neste cliente |
| Ferramentas e identidade | CLI/API/MCP, perfis e limites efetivos | Executa operações no escopo autenticado |
| Entrega | RD020 referenciado, plano, contratos, código e evidências | Guarda a memória durável da demanda |

O processo pertence ao ILIA e usa os recursos nativos do Codex: instruções de projeto, papéis, skills selecionadas e artefatos por entrega. Não há dependência de framework externo de processo.

### 3.1 Separação física

Recomendação de evolução: manter um catálogo reutilizável de capacidades e um workspace privado por cliente. Neste primeiro cliente, preparar um workspace TKE completo que já separe essas origens; a extração de um repositório genérico distribuível não bloqueia o piloto.

```text
ILIA/            # pasta a abrir como projeto no Codex
  README.md
  START-HERE.md
  AGENTS.md                            # roteamento e regras permanentes curtas
  .codex/
    config.toml                        # somente configuração suportada pelo Codex
    agents/
      analista_demanda.toml
      arquiteto_integracao.toml
      engenheiro_dados.toml
      validador_qualidade.toml
      revisor_tecnico.toml
  plugin.json                          # pacote ILIA e apresentação no Codex
  .codex-plugin/plugin.json            # compatibilidade do pacote
  skills/                             # capacidades e procedimentos separados
    generalistas/                     # 24 habilidades oficiais
      azure-data-factory/SKILL.md
      azure-storage/SKILL.md
      ...
    procedimentos/tke/                # 5 procedimentos do cliente
      ilia-refinar-rd020/SKILL.md
      ilia-arquitetura-tke/SKILL.md
      ilia-alterar-carga-tke/SKILL.md
      ilia-engenharia-tke/SKILL.md
      ilia-evoluir-contexto/SKILL.md
    coordenacao/ilia/SKILL.md        # seleção de capacidades e contexto
    common/                           # dependências técnicas compartilhadas
    index.json                        # classificação e caminhos
  dist/ilia/                        # plugin plano gerado pelo instalador
  vendor/
    <fornecedor>/<revisao>/             # somente dependências compartilhadas exigidas
  capabilities/
    catalog.json                       # inventário próprio, não loader nativo
    upstream.lock.json                 # revisão, origem, licença, hashes
    coverage.md                        # cobertura e limitações de cada capacidade
  clients/tke/
    README.md
    context-index.json                 # índice próprio consumido pelo roteamento
    sources/                           # originais internos preservados e manifesto
    business/                          # glossário, indicadores, domínios e donos
    architecture/                      # arquitetura alvo e contratos entre serviços
    standards/                         # regras extraídas do guia e exceções aprovadas
    environment/                       # IDs não secretos e estado de verificação
    decisions/                         # ADRs, inclusive itens em validação
    templates/                         # RD020 e artefatos auxiliares
  contracts/                           # JSON Schema dos artefatos próprios
  deliveries/BI-NNNN/
    demand.json
    readiness.json
    context-snapshot.json
    plan.md
    data-contract.json
    validation-plan.md
    evidence-index.json
    review.md
    release.md
    handoff.md
  tools/                               # validadores e adaptadores pequenos
  tests/                               # testes dos contratos e do roteamento
  docs/                                # documentação do produto
```

Essa árvore descreve o destino planejado. O projeto ILIA já contém sua estrutura documental inicial e papéis nativos; capacidades de fornecedores e ferramentas ainda serão implementadas nas etapas indicadas. Código de ADF, notebooks, SQL  permanece no repositório de produto definido pela equipe, ligado à entrega por caminho e commit. Não duplicar fontes de implantação dentro de `deliveries`.

`catalog.json`, `context-index.json` e `upstream.lock.json` são formatos deste projeto. O Codex não os interpreta automaticamente. `AGENTS.md`, as skills locais e os validadores planejados fazem essa ligação. Da mesma forma, colocar um guia em uma pasta não garante que cada agente o leia.

### 3.2 Carregamento obrigatório de contexto

O `AGENTS.md` da raiz instrui a confirmar `client_id=tke`, ler o índice de contexto, as regras essenciais do guia e os documentos pertinentes à demanda antes de planejar mudanças. Os subagentes recebem os mesmos identificadores de cliente, versão do guia, referência do RD020 e limites de operação.

Documentos longos são carregados por assunto. Regras essenciais ficam em um resumo curto com referência à seção original; os detalhes continuam em suas fontes. Cada entrega grava o conjunto de documentos e revisões efetivamente utilizados em `context-snapshot.json`.

Uma futura troca de cliente deve ocorrer em outro workspace ou com isolamento efetivo e seleção explícita. Não manter contextos de clientes diferentes carregados indiscriminadamente na mesma sessão.

## 4 Capacidades técnicas gerais de fornecedores

O catálogo detalhado e os limites da pesquisa estão em [Fontes oficiais](../research/catalogo-oficial-e-fontes.md). As opções abaixo são candidatas pesquisadas, não plugins instalados nem uma certificação de compatibilidade com o ambiente TKE.

| Domínio | Fonte prioritária | Uso planejado |
|---|---|---|
| ADF e SHIR | MicrosoftDocs/Agent-Skills, `azure-data-factory` | Pipelines, activities, datasets, linked services, conectores e runtime |
| Synapse | MicrosoftDocs/Agent-Skills, `azure-synapse-analytics` | SQL, fontes externas, formatos, permissões e compatibilidade de consumo |
| ADLS Gen2 e Azure Files | MicrosoftDocs/Agent-Skills, `azure-storage`; microsoft/azure-skills como alternativa selecionada | Paths, namespaces, RBAC/ACL e interfaces Storage |
| Databricks | databricks/databricks-agent-skills | Core, documentação e SDK; demais especialidades por demanda |
| consumo a jusante | microsoft/skills-for-fabric, pacote `consumo a jusante-authoring` | Modelos semânticos, definições de relatórios e fluxos PBIP, após validar suporte local |
| Dataflows Gen2 | microsoft/skills-for-fabric | Somente quando a demanda for Gen2/Fabric |
| consumo a jusante Gen1, gateways e apps | Documentação oficial e APIs consumo a jusante; validar cobertura das skills selecionadas | Cobrir lacunas com adaptadores pequenos, sem prometer que uma skill Gen2 cobre Gen1 |
| Logic Apps, Functions, Key Vault e Monitor | Catálogo oficial Microsoft por serviço | Carregamento quando houver dependência da demanda |

`microsoft/skills` também é um catálogo oficial útil para SDKs, mas não será instalado em paralelo com todo o pacote `microsoft/azure-skills`: há sobreposição. Preferir uma origem por capacidade, registrada no catálogo.

### 4.1 Critérios para admitir uma skill

1. Confirmar organização, caminho, licença e revisão de origem; fixar commit ou release na implementação, nunca depender implicitamente de `main`.
2. Ler `SKILL.md` e suas dependências. A marca oficial não significa que toda instrução se aplica a qualquer host, tenant ou arquitetura.
3. Preservar referências, scripts e recursos compartilhados. Algumas skills Fabric dependem de pastas `common` fora da pasta da própria skill; a simples cópia de um `SKILL.md` pode quebrá-las.
4. Conferir host Codex, Windows/PowerShell, CLIs, MCPs, rede e audiences. Não executar comandos de Copilot/Claude como se fossem comandos Codex.
5. Revisar efeitos da instalação: hooks, agentes, MCPs e scripts. Selecionar uma skill em um instalador não garante que outros componentes não sejam registrados.
6. Classificar a capacidade como `discovered`, `reviewed`, `validated` ou `enabled`. Somente `enabled` entra na distribuição ativa.
7. Preservar o conteúdo oficial e registrar adaptações em referências locais ou patches documentados. Não inserir nomes TKE nas skills de fornecedor.
8. Fazer a instalação e atualização no escopo do projeto quando tecnicamente suportado. Nenhuma instalação global silenciosa.

Para Jobs/Lakeflow, o catálogo pode registrar a capacidade como disponível para evolução. O perfil TKE não a seleciona no fluxo corrente. Skills de migração Fabric, deploy genérico, RBAC e criação de infraestrutura não entram por associação de palavras.

## 5 Contexto TKE conforme o guia

### 5.1 O que é conhecimento, regra e procedimento

| Informação | Classificação | Destino |
|---|---|---|
| Fórmula de um indicador, granularidade e regras de negócio | Conhecimento de negócio com fonte e dono | `business` e RD020 da demanda |
| ADF orquestra notebooks e lake separado em QA/Prod | Arquitetura alvo | `architecture` |
| Novos nomes em português/snake_case; landing imutável | Padrão técnico | `standards`, com referência ao guia |
| Host, factory, storage account, tenant e cluster selecionado | Configuração não secreta | `environment` |
| Como conduzir uma entrega TKE | Procedimento repetível | Skills contextuais `skills/procedimentos/tke/ilia-*` |
| Padrão UC, método de consumo Delta ou exceção aprovada | Decisão rastreável | `decisions` |

Cada registro de contexto contém ID, tipo, cliente, fonte, seção, versão/hash, estado, data de validação quando houver, dono quando conhecido e eventual substituição. Estados distintos: `target_standard`, `declared_current`, `verified_metadata`, `pending_validation`, `superseded`. Conhecimento de negócio também registra conflitos; não preencher dono desconhecido com um nome inventado.

### 5.2 Plataforma e padrões alvo

| Componente | Diretriz para o novo desenvolvimento |
|---|---|
| ADF | Orquestra ingestão, notebooks e dependências. Reutilizar templates aprovados; escolher Padrão, Adaptado ou Arquitetura conforme o guia |
| SHIR | Runtime self-hosted para fontes privadas/on-premises; nó único conforme guia. Não confundir com gateway consumo a jusante |
| Azure Files | Compartilhamentos de troca com sistemas externos quando aplicável; não são contêineres de camada nem SHIR |
| ADLS Gen2 | QA `datalakeqa01`, Prod `datalakeproduction01`; mesmo path relativo nas duas contas |
| Landing | Fonte preservada, colunas técnicas, append por lote, imutável; data de ingestão UTC |
| Staging | Limpeza, tipos e deduplicação; chave e estratégia de atualização definidas no RD020 |
| Curated | Regras de negócio e qualidade definidas no RD020; contrato pronto para Synapse |
| Databricks | Notebooks chamados pelo ADF; reutilizar o cluster autorizado informado pela TKE, sem criar cluster ou ligá-lo como teste |
| Mounts | Contexto de acesso do cliente. Identificar o mapeamento autorizado por ambiente; não derivar arquitetura a partir de notebooks atuais nem executar mount/unmount como preflight |
| Unity Catalog | Padrão descrito na seção 5 do guia; implementação, external locations e compatibilidade ainda dependem dos critérios de validação nele registrados |
| Synapse | Disponibilização de novos desenvolvimentos somente em `03-curated`, por contrato de consumo e objetos SQL suportados |
| consumo a jusante | Consome Synapse; workspaces, modelos, dataflows, relatórios, dashboards, apps, RLS e gateways somente conforme a demanda |
| Logic Apps | SharePoint para landing; preservar arquivo original e nomes conforme guia |
| Function App | Integração de refresh consumo a jusante acionada pelo ADF, respeitando a implementação aprovada |
| Monitor e logs | Alertas ADF/SHIR e rastreio por run_id; run_log é componente planejado em validação no guia |

O usuário informou um único cluster utilizado: registrar como `declared_current`. O ID, sua adequação a QA, concorrência e acesso permanecem requisitos da execução futura. Não se fará inventário do Databricks para extrair padrões neste projeto.

Novos objetos seguem o guia; o legado não é renomeado ou migrado por conveniência. O escopo do novo produto inclui consumo a jusante, mas não obriga cada demanda a passar por todos os serviços.

### 5.3 Retenção, histórico e qualidade

Separar três decisões: janela histórica de negócio; estratégia de manutenção (append, merge, substituição e tratamento de deletes); retenção física dos arquivos. Uma não define automaticamente a outra. Retenção física sem regra aprovada não produz exclusão; landing permanece imutável.

O guia prevê módulo comum de Data Quality chamado pelos notebooks de staging e curated, ainda não um componente implantado. A implementação proposta terá funções reutilizáveis, configuração por contrato e resultados por regra. O notebook de qualidade/curated executa a validação antes de promover os dados de staging para curated; não cria uma camada extra nem lê uma camada anterior pulando a intermediária.

Verificações mínimas: schema, contagem reconciliada, chaves nulas, duplicação e domínio. Cada regra define severidade, ação, tolerância quando aplicável e critério RD020. Dado inválido pode falhar ou receber substituição somente quando o RD020 assim determinar. Contrato quebrado interrompe o lote. Nunca transformar ausência de arquivo em zero linhas válido.

Quarentena é evolução posterior, marcada em validação no guia; não criar caminho ou mecanismo obrigatório nesta primeira versão. Logging do resultado da qualidade integra o run_log somente após sua implementação/validação. Falha no notebook continua falha no ADF.

### 5.4 Contrato de consumo Synapse

O consumidor lê arquivos acessíveis no ADLS, não o nome de uma tabela managed no catálogo Databricks. Registrar separadamente `storage_format`, `catalog_registration`, `physical_uri`, `publication_uri` e `sql_reader`.

O guia admite duas alternativas em validação: Delta externo no ADLS e tabela managed com materialização posterior para consumo. Não converter a preferência por Delta externo em afirmação de compatibilidade universal.

Delta usa arquivos Parquet mais log transacional. **Ler os arquivos internos de uma pasta Delta como Parquet comum não equivale a ler seu snapshot** e pode ignorar exclusões, atualizações e versões.

O plano de cada demanda deve escolher e registrar:

- Publicação de um snapshot Parquet em pasta própria de `03-curated`, lido pela tabela externa Parquet; se houver fonte Delta, materializar o snapshot escolhido pelo leitor Delta. Não usar a pasta interna Delta como atalho Parquet.
- Ou consumo Delta compatível pelo mecanismo explicitamente suportado e validado. A documentação atual Microsoft indica limitações do leitor serverless e não recomenda criar tabelas externas diretamente em pastas Delta; `OPENROWSET`/view é uma alternativa a avaliar quando aplicável. Isso exige ADR de conciliação com o guia antes da execução.

Não resolver esse ponto atualizando protocolo ou regravando tabelas existentes. `reader=1/writer=2`, sem deletion vectors/row tracking, é critério do guia para testar a opção Delta, não certificado suficiente de suporte de todos os recursos, checkpoints e padrões SQL. Testar tipo de pool, schema, mapeamento de colunas, formato, rede e identidade runtime.

DDL externo aponta para o URI publicado combinando `DATA_SOURCE.LOCATION` com a `LOCATION` relativa; `FILE_FORMAT` deve corresponder ao conteúdo real. Um nome de schema ou sufixo QA não define ambiente. DDL idempotente e reconciliação de contagens integram a validação; preservar o último dado válido durante falhas de publicação.

### 5.5 consumo a jusante

Tratar dataset como modelo semântico. Distinguir ADF datasets de consumo a jusante datasets, ADF Mapping Data Flow de consumo a jusante Dataflow Gen1 e Fabric Dataflow Gen2. A versão do dataflow é parte obrigatória do escopo técnico.

Refinar workspace, fonte Synapse, modelo novo/reutilizado, import/DirectQuery quando relevante, transformação, medidas/DAX, granularidade, relações, filtros, layout, perfis/RLS, gateway quando necessário, refresh, app/audience e acesso. A localização no mesmo tenant não prova permissão em todos esses objetos.

Refresh é operação assíncrona; registrar aceitação e estado final separadamente. Modelos/dataflows são os alvos usuais de atualização de dados; o relatório consome o modelo. Não assumir uma API genérica de refresh de relatório a partir do texto resumido de arquitetura. A integração exata com a Function App requer seu contrato técnico antes de executar alterações.

O inventário consumo a jusante de 05/11 é evidência histórica de visibilidade da conta usada, não padrão nem acesso atual. A conta Giovanna foi desconectada a pedido do usuário e não será reautenticada ou reutilizada silenciosamente.

## 6 Arquitetura dos agentes

O coordenador é a sessão principal Codex. Subagentes são papéis especializados acionados por etapa, não serviços Azure permanentes. Máximo inicial proposto: três subagentes simultâneos, limitado também pelo host; várias tarefas serão sequenciais.

| Papel | Entradas | Saída | Limites |
|---|---|---|---|
| Coordenador | Solicitação, cliente e estado da entrega | Plano de trabalho, delegações e consolidação | Não inventa requisito ou aprovação |
| Analista de demanda | RD020, cinco modelos, roteiro e glossário | readiness e perguntas vinculadas aos campos | Não estima benefício ou regra sem fonte |
| Arquiteto de integração | Readiness, guia, contratos e ambiente | Plano e decisões entre serviços | Não usa código legado como padrão alvo |
| Engenheiro de dados | Plano técnico e contrato aprovados | Artefatos ADF/notebooks/SQL nos repos corretos | Uma posse de escrita por arquivo; sem deploy implícito |
| Especialista BI | Contrato Synapse e especificação BI | Modelo/dataflow/relatório e plano de validação | Não confundir Gen1, Gen2, gateway e SHIR |
| Validador de qualidade | Critérios, fixtures e resultados de execução | Evidências, contagens e falhas por critério | Não certifica integração por análise estática |
| Revisor técnico | Diff, plano, guia e evidências | Achados priorizados e lacunas | Revisão independente do implementador |

O coordenador mantém documentação com os resultados dos responsáveis; um agente documentador permanente não é requisito do MVP. Skills são compartilhadas e carregadas por necessidade, em vez de um agente fixo por serviço. Revisores usam contexto TKE tão explicitamente quanto implementadores.

O roteamento entre papéis e as transições da entrega são procedimentos da sessão coordenadora, não um novo motor autônomo. A versão inicial testa contratos com código e avalia decisões de agentes por ensaios locais com resultados registrados. Não há um adaptador genérico que intercepte respostas de todas as APIs ou execute a máquina de estados sozinho.

Cada delegação contém `delivery_id`, `client_id`, papel, objetivo, inputs/revisões, contexto obrigatório, arquivos sob responsabilidade, operações permitidas, evidência esperada e condição de parada. Cada resposta contém status, achados, referências, arquivos alterados, testes realmente executados e pendências.

A checagem de handoff recebe o payload, o snapshot e a lista de handoffs ativos para comparar os arquivos sob responsabilidade. O coordenador mantém essa lista durante a sessão e a registra no handoff de retomada; ela não é descoberta por variável global oculta.

Papéis não criam isolamento de credenciais nem permissões independentes. IAM, sandbox e políticas efetivas continuam valendo. Operações com custo ou efeito externo permanecem delimitadas pelo escopo autorizado.

## 7 Fluxo principal por demanda

```mermaid
flowchart TD
    A[RD020 e chamado] --> B[Classificar modelo 1 a 5]
    B --> C{Obrigatórios completos e aprovados?}
    C -- não --> D[Perguntas com dono e impacto]
    D --> A
    C -- sim --> E[Plano técnico e contrato de dados]
    E --> F[Implementação e revisão local]
    F --> G[QA isolado conforme escopo]
    G --> H[Evidências técnicas e validação de negócio]
    H --> I[PR e pacote de release]
    I --> J[CAB e publicação manual]
    J --> K[Verificação e documentação]
```

### 7.1 Refinamento e prontidão

Classificar entre: 1 Nova carga; 2 Alteração de carga; 3 Novo relatório consumo a jusante; 4 Alteração de relatório; 5 Relatório mais carga. Carga nova/alterada deve ainda explicitar snapshot/incremental, histórico/backfill e reutilização Padrão/Adaptado/Arquitetura.

O readiness comum exige chamado, dono, aprovador/validador, problema, benefício ou justificativa qualitativa, escopo, sistemas/consumidores, ICS/ITGC/financeiro, acesso/LGPD, critérios verificáveis, pelo menos dois cenários técnicos e dois de negócio.

O bloco de carga exige fonte/conector/formato, rede/SHIR, acesso, volume, frequência/limite/timezone, granularidade/chave, carga inicial, watermark, updates/deletes, chegada tardia, histórico/reprocessamento, retenção e regras de nulos/duplicatas. Os estados são `complete`, `pending` ou `not_applicable`; não aplicável exige justificativa. Falta de requisito bloqueia a etapa dependente, não toda investigação documental.

O bloco BI exige indicador/cálculo/visual, dados disponíveis no Synapse, workspace, modelo e consumidores, filtros/RLS, refresh/gateway e audiência. Alterações exigem hoje/depois, ID/link exato, impacto, reprocessamento e regressão. Os campos finais continuam no RD020, em inglês.

### 7.2 Caminho técnico completo do modelo 5

1. ADF usa conector/SHIR ou integração aprovada para ingerir na landing. Logic Apps entra para a fonte SharePoint quando aplicável.
2. Landing registra lote, origem e data UTC. Arquivo reenviado não sobrescreve o original.
3. Notebook de staging lê somente landing, aplica tipagem, limpeza e deduplicação e mantém o histórico definido. Usa o cluster e a identidade autorizados.
4. Notebook de curated lê staging, usa o módulo comum de qualidade e aplica as regras de negócio, inclusive retenção lógica definida no RD020. Escreve somente dados aceitos pelo contrato.
5. O resultado é publicado no ADLS em contrato compatível com Synapse; uma materialização adicional somente existe se a alternativa escolhida exigir e tiver escopo definido.
6. Synapse expõe a relação SQL aprovada para a pasta curated. Validam-se leitura, tipos, contagens e permissões runtime.
7. consumo a jusante reutiliza ou cria dataflow/modelo conforme necessidade, cria/altera relatório e valida medidas e RLS. Gateway é configurado/reutilizado apenas se a conectividade exigir.
8. ADF/Function App coordena atualização na ordem de dependência; falhas impedem declarar sucesso de ponta a ponta. Validação de negócio, CAB e publicação seguem os níveis do guia.

Uma demanda só de relatório, com contrato existente, começa na disponibilização já aprovada e não recria a ingestão. Uma correção localizada não executa todas as etapas por padrão.

### 7.3 Estados da entrega e evidência

Estados próprios de acompanhamento: `received`, `refining`, `ready_for_planning`, `planned`, `implementing`, `ready_for_qa`, `technical_validated`, `business_validated`, `ready_for_cab`, `cab_approved`, `published`, `verified`, `closed`. Bloqueios são registros associados ao estado atual, não aprovação presumida.

Cada transição exige evidência ou aceite correspondente. Estado de autenticação é separado de estado de demanda. PR aprovado não equivale a CAB; submissão de execução/refresh não equivale a conclusão; `technical_validated` não equivale a entrega pronta pelo guia.

O registro de evidência contém critério, teste, resultado (`passed`, `failed`, `not_run`, `blocked`), ambiente, commit, run_id, janela UTC, contagens agregadas e limitações. Evidências não carregam linhas pessoais, segredos ou tokens.

## 8 Contratos do projeto e ferramentas mínimas

Os formatos abaixo serão definidos como JSON Schema no plano de implantação. Não são funcionalidades já existentes no Codex.

| Artefato | Campos mínimos |
|---|---|
| `demand.json` | schema_version, delivery_id, client_id, req_ref, jira_key, demand_type, rd020 {location, version, sha256}, owner, stage |
| `readiness.json` | delivery_id, status, requirements [{id, status, evidence_ref, question, owner}], decision_ref |
| `context-snapshot.json` | delivery_id, client_id, guide {version, sha256}, documents [{id, version, sha256}], capabilities [{name, revision}], decisions |
| `data-contract.json` | delivery_id, source, entity, grain, columns, keys, strategy, watermark, history, retention, layers, publication, quality_rules, consumers |
| `evidence-index.json` | delivery_id, criteria [{id, result, artifacts, execution_context, limitations}], review_ref |
| `handoff.json` | delivery_id, client_id, role, objective, inputs, required_context, owned_paths, allowed_operations, expected_output |

Regras de qualidade de dados usam `id`, `criterion_id`, `kind`, `columns`, `severity`, `action` e `parameters`. `kind` inicial: schema, row_count, not_null, unique, domain. `action`: fail, substitute ou warn; substitute exige regra RD020; contrato quebrado sempre fail. Quantidades e tolerâncias não são inventadas pelo validador.

Ferramentas locais iniciais: validar schemas/links, avaliar prontidão por campos, montar pacote de contexto, verificar perfil/tenant sem revelar token e conferir path QA/Prod. Preferir a biblioteca padrão Python para roteamento e JSON; usar `jsonschema` como dependência de validação explícita se necessário. Scripts não executam login, cargas, compute, DDL ou deploy durante simples validação local.

Essas checagens são controles auxiliares. Não pretendem interceptar e tornar segura qualquer chamada arbitrária ao terminal; controles de acesso reais continuam externos.

## 9 Ambientes e autenticação

Reutilizar o mapa de ambientes não secreto como ponto de partida para IDs, nunca como prova de acesso. Manter contexto separado por serviço, conta e tenant. O tenant ARM/Databricks documentado é distinto do contexto externo TKE-LATAM/consumo a jusante; não eleger um default único para toda a plataforma.

No Windows, resolver e registrar o caminho absoluto do perfil selecionado: o sandbox pode redirecionar `LOCALAPPDATA`. Não copiar caches de credenciais para o projeto. Login/MFA é ação humana; logout solicitado deve ser respeitado. Perfis da pessoa desenvolvedora não substituem identidades runtime de ADF, Databricks, Synapse ou gateway.

Preflight local confirma cliente, host/recurso, tenant, conta, audience e operação. Uma consulta de metadados limitada pode provar acesso ao recurso; não iniciar cluster, notebook, warehouse, refresh ou carga para testar conexão. RBAC Azure, ACL ADLS, permissões SQL, workspace consumo a jusante e gateway são controles distintos.

QA precisa de contas/paths/schemas e fonte de teste apropriados, além de branch. Recurso compartilhado requer acordo de concorrência; não iniciar/parar um cluster comum como limpeza. Publicação continua manual após CAB, sem mudança automática do processo da equipe.

## 10 Adoção gradual e critérios do piloto

Fase A: projeto Codex e contexto alvo do guia, sem acesso em nuvem obrigatório. Fase B: capacidades oficiais selecionadas, contratos e agentes; validar com fixtures locais. Fase C: nova carga em QA no padrão documentado, com qualidade e consumo Synapse testados. Fase D: completar BI e validação de negócio para o modelo 5. Fase E: pacote de release e verificação pelo processo manual vigente.

Escolher uma demanda real pequena com fonte conhecida, dono e QA disponíveis. Não usar exemplos do template como demanda autorizada. Fixture sintética pode validar ferramentas locais; não comprova integração real.

Critérios de aceite do projeto:

- Cada serviço principal possui capacidade oficial selecionada ou lacuna explícita com referência oficial e adaptação delimitada.
- Qualquer agente consegue retomar uma demanda lendo seus artefatos sem depender deste chat.
- O contexto TKE aplica o guia, sem extrair padrões de notebooks existentes.
- RD020 incompleto não é declarado pronto; regras de negócio não são inventadas.
- Carga segue landing → staging → curated; qualidade, falha e idempotência têm critérios verificáveis.
- O contrato de consumo impede tratar a pasta interna Delta como Parquet avulso e exige decisão para compatibilidade Synapse.
- Um teste deliberado de falha confirma propagação ao ADF e preservação do último resultado válido no escopo aprovado.
- BI distingue Gen1/Gen2, modelos/relatórios e SHIR/gateway; medidas/RLS possuem cenários do RD020.
- A entrega distingue validação local, QA, validação de negócio, CAB, publicação e verificação.

## 11 Decisões abertas com momento de resolução

| Decisão | Proposta ou tratamento | Quando resolver |
|---|---|---|
| Nome, pasta definitiva e remoto privado do novo projeto | Nome de trabalho acima; sem criar remoto neste planejamento | Ao materializar o workspace |
| Distribuição das skills oficiais | Instalação suportada ou cópia versionada com dependências; uma origem por capacidade | Antes de habilitar cada skill |
| Modelo de IA por papel | Usar configuração disponível do Codex; não fixar modelo ou preço neste desenho | Na configuração do host |
| Uso de UC/external locations ou materialização de consumo | ADR baseado na seção 5 e suporte real do leitor | Antes do primeiro contrato Synapse executável |
| Cluster, fonte de teste, QA e rede | Informação operacional necessária, ainda sem inventar IDs | Antes de execução em QA |
| Caminho oficial/versionamento do RD020 e aprovadores reais | Preservar referência do processo TKE | Na primeira demanda real |
| Repositório de notebooks, SQL e BI e formato PBIP/TMDL/PBIR | Confirmar ferramenta/versão e repo de produto; não presumir artefatos atuais | Antes de implementar o componente |
| DQ, run_log e eventual quarentena | DQ/run_log na evolução alvo; quarentena posterior | Contratos antes do piloto; quarentena por escopo próprio |

Essas decisões não impedem preparar e revisar o planejamento, mas bloqueiam as operações que dependem delas. Não há necessidade de reconectar contas ou acessar o Databricks para concluir este desenho.

## 12 Fontes e plano associado

- [Catálogo oficial, fontes internas e conciliações](../research/catalogo-oficial-e-fontes.md).
- [Plano de implantação por entregas](../plans/ilia-implantacao.md).

Este desenho acompanha a estrutura inicial independente do ILIA. Skills de fornecedores, conectores e execução em nuvem continuam como etapas de implantação; nenhum recurso de nuvem foi alterado.
