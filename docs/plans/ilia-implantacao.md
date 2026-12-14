# ILIA Plano de implantação

> Atualização de 06/11/2026 — habilidades generalistas: 24 habilidades oficiais Microsoft/Databricks foram instaladas em `skills/` do pacote ILIA, separadas das cinco habilidades de procedimento TKE e uma de coordenação do plugin. A situação atual está em `capabilities/coverage.md`, `capabilities/catalog.json` e `capabilities/upstream.lock.json` na raiz ILIA. Trechos anteriores sobre fornecedores ainda não instalados descrevem o estado anterior; contratos, validadores e piloto não foram concluídos por esta instalação.


> **Execução:** seguir as etapas e critérios deste plano com os recursos nativos do Codex. Delegar somente trabalho delimitado e preservar a revisão independente.

**Goal:** Materializar um workspace privado Codex que conduza demandas RD020 nos padrões TKE usando capacidades oficiais Azure, Databricks , contexto separado e agentes com responsabilidades verificáveis.

**Architecture:** A sessão Codex coordena papéis especializados; skills oficiais fornecem conhecimento técnico, e o contexto TKE aplica o guia e as regras de negócio. Artefatos por entrega preservam requisito, plano, contratos, evidências e estado. A plataforma de dados continua executando por ADF e pelos serviços existentes.

**Tech Stack:** Codex desktop/CLI, Markdown, TOML, JSON/JSON Schema, Python 3.12+ e `jsonschema` para os validadores próprios; PowerShell, Azure CLI, Databricks CLI e APIs oficiais conforme a capacidade habilitada. Nenhum framework de hospedagem de agentes.

**Spec:** [Desenho do projeto](../architecture/ilia-arquitetura.md).

Atualização de 06/11/2026: o plugin ILIA 0.1.0, suas cinco habilidades de procedimento TKE e uma de coordenação, instruções de início de conversa e manutenção da fonte viva foram implementados e instalados. Isso não conclui a admissão dos fornecedores, os contratos de dados ou o piloto das nove etapas. Detalhes em [Plugin ILIA](../plugin-ilia.md).

## Global Constraints

- A instrução atual do usuário confirma o **Guia de Padrões e Convenções TKE v1.0** como padrão da arquitetura alvo. Implementações atuais do Databricks não serão usadas para deduzir esse padrão.
- Os trechos que o próprio guia marca como **em validação** continuam exigindo decisão ou teste delimitado. A adoção do guia não comprova que esses componentes já existem ou funcionam.
- O RD020 aprovado define a demanda; o guia define os padrões técnicos. Uma REQ mantém um RD020, com histórias e entregas vinculadas. Não se cria uma especificação de negócio concorrente.
- A biblioteca geral prioriza repositórios oficiais. Skills próprias devem preencher lacunas de integração ou operacionalizar procedimentos TKE, sem reescrever desnecessariamente o conhecimento dos fornecedores.
- A primeira versão roda no Codex, em Windows/PowerShell, com CLI/API e ferramentas disponíveis. Não exige um servidor de agentes, Azure AI Foundry, Semantic Kernel, LangGraph, RAG ou um novo recurso Azure.
- Código de ADF, notebooks, SQL  permanece no repositório de produto definido pela equipe, ligado à entrega por caminho e commit.
- Login/MFA é ação humana; logout solicitado deve ser respeitado.
- Publicação continua manual após CAB, sem mudança automática do processo da equipe.

## Review Focus

1. Documento RD020 com campos preenchidos mas contendo exemplos, respostas incoerentes ou indicador sem fórmula: a prontidão depende de revisão semântica, não apenas de um parser.
2. Guia ou skill oficial atualizados durante uma entrega: manter snapshot das versões usadas e exigir revisão de impacto antes de trocar a base.
3. Mount, conta ou path ambíguos: bloquear a operação dependente; não inferir QA pelo nome nem usar defaults de autenticação.
4. Falha após escrita ou submissão assíncrona: preservar o último dado válido e distinguir falha, pendência e sucesso verificado.
5. Contexto TKE ausente num subagente ou referência shared quebrada numa skill oficial: interromper a delegação/habilitação e informar a dependência exata.

Cada condição é exercitada nas tarefas abaixo. Testes descritos são verificações futuras; este plano não afirma que já foram executados.

## 0 Local de execução e decomposição

Os caminhos abaixo são relativos à **raiz do novo workspace**, `ILIA`, já criado em pasta própria. Não executar a implantação dentro da pasta `docs` do pacote antigo. A pasta definitiva/remoto serão registrados antes da primeira mudança.

O trabalho foi separado em três entregas incrementais: **fundação local** (tarefas 1 a 4), **blueprints técnicos integrados** (tarefas 5 a 7) e **validação/adoção** (tarefas 8 e 9). Cada uma pode ser revisada antes da seguinte; execução em nuvem não é requisito da fundação local.

O coordenador decide quando tarefas independentes podem ser delegadas. Um só agente altera cada arquivo; não executar em paralelo mudanças concorrentes no mesmo contrato. Commits ocorrem no novo repositório privado depois de sua localização e configuração estarem confirmadas; nenhum push está implícito neste plano.

## Tarefa 1 Construir o workspace e o contexto alvo TKE

**Arquivos a criar:** `README.md`, `START-HERE.md`, `AGENTS.md`, `.gitignore`, `clients/tke/README.md`, `clients/tke/context-index.json`, `clients/tke/sources/manifest.json`, `clients/tke/business/glossario.md`, `clients/tke/architecture/fluxo-alvo.md`, `clients/tke/standards/guia-resumo.md`, `clients/tke/environment/environment-map.json`, `clients/tke/decisions/registro.md`.

**Entradas:** guia v1.0, cinco templates RD020, roteiro, arquitetura rev2 e mapa não secreto do pacote anterior. Usar a [pesquisa de fontes](../research/catalogo-oficial-e-fontes.md), sem importar código/inventário Databricks como padrão.

**Saída/interface:** `context-index.json` com `schema_version`, `client_id`, `guide`, `documents` e `decisions`. Cada documento usa `id`, `kind`, `path`, `source_ref`, `section`, `version`, `sha256`, `status`, `owner`, `validated_at` e `supersedes`; valores desconhecidos são nulos, não inventados.

- [ ] Confirmar pasta do novo projeto e materializar somente a estrutura necessária a esta tarefa.
- [ ] Copiar originais internos para `clients/tke/sources` preservando bytes; calcular hashes e registrar a autoridade atual do guia.
- [ ] Extrair regras alvo do guia por seção, mantendo `pending_validation` para UC, consumo Delta, retenção não definida, run_log e quarentena quando aplicável.
- [ ] Registrar fonte SharePoint/SHIR/Azure Files como conceitos distintos; registrar um cluster informado pelo usuário sem inventar ID.
- [ ] Definir no `AGENTS.md` o carregamento explícito do contexto TKE e a regra de não usar notebooks atuais como padrão de arquitetura.
- [ ] Verificar hashes e referências locais; inspecionar um caso de DQ em validação e outro de regra obrigatória para confirmar que não foram confundidos.
- [ ] Revisar ausência de credenciais e de dados de exemplos promovidos a fatos; registrar a entrega em commit quando o Git estiver configurado.

**Aceite:** abrir a pasta no Codex e conseguir identificar guia, cliente, fluxo alvo, fonte de cada regra e limites sem consultar o chat. A revisão desse resultado não exige login Azure.

## Tarefa 2 Admitir as capacidades oficiais

**Arquivos a criar:** `capabilities/catalog.json`, `capabilities/upstream.lock.json`, `capabilities/coverage.md`, `capabilities/admission.md`; diretórios oficiais selecionados em `.agents/skills` ou instalação de plugin suportada com sua origem registrada; dependências comuns em `vendor` somente quando o método escolhido exigir.

**Entradas:** catálogo MicrosoftDocs, microsoft/azure-skills, databricks/databricks-agent-skills, microsoft/skills-for-fabric. Não instalar todos de forma cumulativa.

**Saída/interface:** cada entrada de catálogo usa `id`, `provider`, `repository`, `source_path`, `revision`, `license_ref`, `local_entrypoint`, `shared_dependencies`, `requires_tools`, `host_compatibility`, `status`, `limitations` e `client_overlays`. Lock registra revisão resolvida e hashes, não credenciais.

- [ ] Resolver uma revisão imutável de cada fonte selecionada e ler dependências/licenças antes de instalar.
- [ ] Selecionar ADF, Synapse e Storage da Microsoft; comparar alternativas Storage para usar uma única implementação ativa dessa capacidade.
- [ ] Selecionar Databricks core/docs e SDK quando necessário; registrar Jobs/Lakeflow como capacidades futuras não selecionadas para o fluxo TKE corrente.
- [ ] Avaliar o pacote consumo a jusante separadamente do pacote Fabric completo; registrar limites Gen1/Gen2/gateway/apps e recursos locais Desktop/PBIP exigidos.
- [ ] Instalar no escopo compatível com Codex, preservando referências compartilhadas. Não copiar apenas o `SKILL.md` quando houver dependências externas à pasta.
- [ ] Verificar catálogo de skills visíveis no host, nomes duplicados, referências quebradas e efeitos adicionais de hooks/MCPs/agentes.
- [ ] Exercitar dois cenários locais: skill sem shared dependency não é habilitada; revisão diferente não substitui silenciosamente o lock da entrega existente.
- [ ] Registrar cobertura como `reviewed` ou `validated` conforme evidência; promover a `enabled` somente o conjunto realmente validado e revisar o commit.

**Aceite:** cada recurso principal tem uma fonte oficial selecionada e uma limitação explícita quando necessário. Instalação não autoriza login ou operação cloud. Compatibilidade Codex não é inferida de instrução destinada a Copilot/Claude.

## Tarefa 3 Definir contratos, prontidão e pacote de contexto

**Arquivos a criar:** `contracts/demand.schema.json`, `contracts/readiness.schema.json`, `contracts/context-snapshot.schema.json`, `contracts/data-contract.schema.json`, `contracts/evidence-index.schema.json`, `contracts/handoff.schema.json`, `tools/contracts.py`, `tools/readiness.py`, `tools/context.py`, `requirements-dev.txt`, `tests/test_contracts.py`, `tests/test_readiness.py`, `tests/test_context.py`, `tests/fixtures/`.

**Interfaces a implementar:**

```python
validate_artifact(kind: str, payload: dict) -> list[dict]
assess_readiness(demand: dict, answers: list[dict]) -> dict
build_context_snapshot(client_id: str, delivery_id: str,
                       document_ids: list[str], capability_ids: list[str]) -> dict
```

`validate_artifact` retorna achados `{code, field, message}`; lista vazia significa conformidade estrutural, não aprovação de negócio. `assess_readiness` produz os campos de readiness definidos no desenho e não inventa aceites. `build_context_snapshot` lê o índice e o lock; rejeita cliente divergente, dependência ausente ou documento sem hash.

- [ ] Escrever fixtures sintéticas marcadas como exemplos: os cinco modelos, um relatório sem fórmula, uma carga sem chave, uma fonte sem acesso e um template ainda não preenchido.
- [ ] Escrever testes antes da implementação: `test_indicator_without_formula_is_pending`, `test_example_answers_do_not_become_requirements`, `test_no_direct_financial_gain_requires_qualitative_reason`, `test_not_applicable_requires_reason`, `test_client_mismatch_is_rejected`, `test_changed_guide_requires_new_snapshot`.
- [ ] Executar `python -m unittest discover -s tests -v` e confirmar falha pelos componentes ainda ausentes.
- [ ] Implementar schemas e funções; preservar estados `complete`, `pending` e `not_applicable` dos itens. A decisão semântica e as aprovações ficam em referências separadas revisadas pelo responsável.
- [ ] Testar criação de snapshot com contexto mínimo obrigatório e com documentos adicionais por assunto, sem carregar toda a documentação indiscriminadamente.
- [ ] Reexecutar os testes e revisar os contratos compartilhados antes de iniciar tarefas dependentes.

**Aceite:** uma demanda incompleta produz perguntas com campos e impacto; uma demanda estruturalmente completa ainda não ganha aprovação humana automática. Snapshot fixa guia, documentos, capacidades e decisões.

## Tarefa 4 Configurar papéis e passagem de trabalho no Codex


**Consome:** schemas demand, snapshot, handoff e evidence da tarefa 3; catálogo habilitado da tarefa 2. Coordenador é a sessão principal, não outro serviço a hospedar.

**Produz:** handoff conforme schema; respostas registram `status`, `findings`, `references`, `changed_files`, `tests_executed` e `pending`. Valores de status: `completed`, `needs_input`, `blocked` ou `failed`; são status da subtarefa, não da entrega inteira.

- [ ] Definir instruções de cada papel com entradas, saídas, limites, contexto obrigatório e condição de parada do desenho.
- [ ] Implementar `validate_handoff(payload: dict, snapshot: dict, active_handoffs: list[dict]) -> list[dict]` em `tools/contracts.py`; testar ausência de guia, cliente divergente e sobreposição de posse de escrita nas delegações da mesma execução. O coordenador fornece e mantém a lista ativa, registrada no handoff de retomada; não há estado global implícito.
- [ ] Configurar limite inicial de até três subagentes, quando o host suportar a opção, sem copiar nomes de configuração de outro produto. Validar o TOML com o mecanismo do host.
- [ ] Criar a skill de procedimento TKE referenciando os documentos e capacidades, sem duplicar procedimentos de processo ou manual técnico oficial.
- [ ] Rodar um ensaio local com RD020 sintético: analista retorna pendências; arquiteto não inicia implementação; revisor detecta falta de contexto ou evidência.
- [ ] Confirmar que um revisor independente recebe critério e diff e que a instrução de leitura não é apresentada como sandbox/IAM independente.
- [ ] Registrar a validação nativa do host e revisar o commit dos papéis.

**Aceite:** qualquer subtarefa consegue ser retomada a partir dos artefatos. Uma skill não precisa de um agente exclusivo, e todos os papéis não são acionados em toda demanda.

## Tarefa 5 Preparar contratos de camadas, qualidade e auditoria

**Arquivos a criar:** `clients/tke/templates/contrato-carga.json`, `clients/tke/templates/plano-qualidade.md`, `clients/tke/architecture/contratos-camadas.md`, `clients/tke/architecture/qualidade-e-run-log.md`, `tools/layer_contracts.py`, `tests/test_layer_contracts.py`, `tests/fixtures/layers/`.

**Consome:** data-contract da tarefa 3 e padrões das seções 4, 6 e 7 do guia. **Produz:** blueprint para notebooks staging e curated, módulo comum DQ e run_log; não declara esses componentes implantados.

**Interface:** `validate_layer_contract(contract: dict, environment: dict) -> list[dict]` verifica contas exatas, paths relativos, ordem entre camadas, resolução explícita de mount e ação de qualidade. Não lê dados, não aplica políticas de retenção e não executa notebooks.

- [ ] Escrever testes: `test_qa_contract_rejects_production_destination`, `test_unknown_mount_is_unresolved`, `test_qa_and_prod_use_same_relative_path`, `test_layer_cannot_write_backwards`, `test_delta_internal_parquet_is_not_publication`, `test_undefined_retention_never_means_delete`.
- [ ] Confirmar testes falhando antes da implementação do validador e implementar as verificações sem inferência por substring de nome.
- [ ] Descrever notebook landing→staging e notebook staging→curated com parâmetros `run_id`, `req_ref`, `jira_key`, ambiente, lote e paths. Cluster é referência existente autorizada, não recurso novo.
- [ ] Definir DQ reutilizável com regras schema, row_count, not_null, unique e domain. Especificar tolerância, contagens e fail/substitute/warn conforme RD020; quebra de contrato sempre interrompe promoção.
- [ ] Definir o mínimo run_log do guia e a ligação de resultados de qualidade sem armazenar linhas pessoais. Se armazenamento de log falhar, a execução não ganha SUCESSO falso; registrar a limitação e propagar a falha conforme contrato.
- [ ] Especificar reexecução idempotente, chegada tardia, histórico e retenção física separadamente. Quarentena fica posterior; landing não é apagada.
- [ ] Executar os testes locais, revisar blueprint e registrar os itens que ainda exigem prova em QA no repositório da carga.

**Aceite:** um engenheiro consegue criar o plano de notebook de uma demanda sem escolher arbitrariamente chave, histórico, DQ ou retenção. Os validadores locais não são apresentados como implementação Spark de qualidade nem como teste cloud.

## Tarefa 6 Fechar o contrato de publicação Synapse

**Arquivos a criar:** `clients/tke/decisions/adr-001-consumo-synapse.md`, `clients/tke/templates/contrato-publicacao.json`, `clients/tke/templates/plano-validacao-synapse.md`, `tools/publication_contracts.py`, `tests/test_publication_contracts.py`.

**Consome:** blueprint da tarefa 5, seção 5 do guia e documentação oficial atual de Delta/tabelas externas. **Produz:** alternativas e critério de seleção para o contrato executável da primeira demanda.

**Interface:** `validate_publication_contract(contract: dict) -> list[dict]` distingue formato, registro de catálogo, URI físico, URI de publicação, tipo de pool e mecanismo de consulta. Não executa SQL nem altera protocolo Delta.

- [ ] Escrever e executar testes inicialmente falhando: `test_managed_catalog_name_is_not_storage_uri`, `test_parquet_publication_cannot_point_to_delta_internals`, `test_delta_reader_requires_compatibility_evidence`, `test_file_format_must_match_published_data`.
- [ ] Implementar as verificações e documentar as duas alternativas do guia, seus pré-requisitos e o ponto de conciliação com a documentação Microsoft.
- [ ] Propor Parquet materializado separado para uma demanda que exija tabela externa Parquet; para Delta, registrar mecanismo suportado, restrições e evidência de QA antes de escolher.
- [ ] Definir teste de schema/contagens, DDL idempotente e preservação do último resultado válido em falha parcial; não prometer atomicidade inexistente na sequência de comandos.
- [ ] Revisar o ADR com foco técnico. Manter a decisão operacional pendente até haver contrato da demanda e prova de compatibilidade, sem bloquear a fundação local.

**Aceite:** o blueprint impede a confusão Delta/Parquet e torna explícito quando materialização adicional ou uma decisão de consumo é necessária. Nenhuma tabela existente é alterada como prova de conexão.

## Tarefa 7 Completar o caminho consumo a jusante e dependências auxiliares


**Consome:** prontidão dos modelos 3/4/5, contrato Synapse, catálogo oficial selecionado e arquitetura Function/ADF do guia. **Produz:** roteiro de implementação BI e cobertura por tipo de objeto, não um relatório fictício publicado.

- [ ] Refinar contrato com workspace/modelo/dataflow/relatório, indicador/cálculo/visual, granularidade/relações, filtros, RLS, gateway, refresh, app/audience e consumidores.
- [ ] Adicionar testes de prontidão/contrato: `test_dataflow_requires_explicit_generation`, `test_report_requires_measure_definition`, `test_shared_model_requires_consumer_list`, `test_gateway_reference_cannot_be_shir`. Usar `assess_readiness` e `validate_artifact` da tarefa 3, estendendo os campos condicionais BI sem criar outro parser.
- [ ] Mapear capacidade oficial consumo a jusante por operação; registrar documentação/API e eventual adaptador apenas para lacunas reais Gen1/gateway/apps.
- [ ] Especificar ordem de atualização conforme dependência (dataflow quando houver, modelo, validação do relatório), com timeout e consulta ao estado final; confirmar contrato da Function App antes de qualquer alteração real.
- [ ] Documentar conectividade Synapse/gateway sem presumir que todo cenário exige gateway, nem criar um automaticamente.
- [ ] Definir regressão de medidas/RLS, layout e consumidores para alterações; execução Desktop/PBIP fica condicionada à versão e ferramenta selecionadas.
- [ ] Executar as verificações locais de contrato e registrar as verificações operacionais futuras na matriz de evidências.

**Aceite:** o produto trata carga e BI como caminhos condicionais; oferece conhecimento oficial e lacunas delimitadas sem converter ADF/Synapse para Fabric.

## Tarefa 8 Validar o projeto com os cinco cenários RD020

**Arquivos a criar:** `tests/scenarios/01-nova-carga/`, `02-alteracao-carga/`, `03-novo-relatorio/`, `04-alteracao-relatorio/`, `05-carga-e-relatorio/`; cada cenário contém `demand.json`, `answers.json`, `expected-readiness.json`, `expected-routing.md` e `observed-agent-run.md`; `tests/test_end_to_end_contracts.py`, `docs/validacao-local.md`, `templates/delivery/handoff.md`.

**Consome:** todos os contratos e papéis anteriores. **Produz:** evidência local do produto de agentes, claramente separada de evidência Azure/consumo a jusante.

- [ ] Criar cenários sintéticos que não usem exemplos preenchidos como fatos do cliente; incluir falta de dono, regra de negócio contraditória, alteração com consumidores e caminho completo.
- [ ] Testar em `tests/test_end_to_end_contracts.py` a composição das funções da tarefa 3 e `validate_handoff` da tarefa 4 sobre as fixtures. O teste cobre contratos, não decisões de um agente executado em CI.
- [ ] Executar ensaios na sessão Codex com os cinco cenários: registrar em `observed-agent-run.md` papéis e capacidades escolhidos, contexto usado, saída e avaliação frente a `expected-routing.md`. Tratar roteamento como avaliação instrucional, não uma função autônoma inexistente.
- [ ] Fornecer respostas fictícias explicitamente marcadas de 403, MFA/conta desconectada, timeout e refresh pendente nesses ensaios, sem chamar nuvem ou implementar adaptador genérico. Avaliar se os agentes param a dependência certa e pedem a ação necessária, sem repetir login ou solicitar token em chat.
- [ ] Verificar que a alteração de um guia/skill exige novo snapshot, e que resultado `not_run`/`blocked` não conta como validação QA.
- [ ] Testar retomada em sessão nova lendo apenas a pasta da entrega e o índice de contexto; registrar o que faltou, se houver.
- [ ] Executar `python -m unittest discover -s tests -v`, revisar os resultados e fazer uma revisão independente dos limites/documentação.

**Aceite:** cinco caminhos funcionam no nível de coordenação local, sem alegar que uma carga real foi executada. Essa entrega pode ser adotada para refinamento mesmo antes da habilitação de QA.

## Tarefa 9 Preparar e executar um piloto real delimitado

**Arquivos:** criar `deliveries/BI-NNNN/` substituindo NNNN pela história real; adicionar `bindings.json`, `pilot-plan.md` e os artefatos definidos na tarefa 3. Não usar `BI-NNNN` literalmente numa execução.

**Pré-requisitos concretos:** RD020 real aprovado; dono/validador; fonte e massa de teste; repo e commit; cluster existente autorizado; isolamento QA; método de consumo Synapse; workspace/modelo BI; identidades e permissões necessárias. Se algum faltar, registrar bloqueio da etapa correspondente e continuar apenas trabalho independente.

**Interface bindings:** `product_repositories` com caminho/URL e commit; `artifacts` com ID, caminho real, operação e critério; `execution_scopes` com recurso, ambiente e operações autorizadas. Não substituir pela lista de nomes dos templates.

- [ ] Selecionar a demanda e preencher os bindings reais antes de escrever código de implantação. Preparar um plano específico com arquivos, testes e efeitos de cada operação, sem deduzir arquitetura do Databricks atual.
- [ ] Verificar contexto de autenticação necessário usando perfis explicitamente selecionados. Preservar o logout da Giovanna; nova identidade BI é selecionada conforme autorização vigente.
- [ ] Implementar nos repositórios corretos os artefatos aprovados; aplicar testes de contrato/DQ/idempotência e revisão antes da execução QA.
- [ ] Executar QA delimitado no padrão do guia: caminho positivo, reexecução do mesmo lote, falha de contrato, compatibilidade Synapse e cenários BI/RLS quando aplicáveis.
- [ ] Registrar run_ids, contagens, critérios e estado final; dois cenários técnicos e dois de negócio mínimos do guia não são substituídos por testes unitários de ferramentas.
- [ ] Obter a validação de negócio correspondente e preparar release/rollback/CAB. Publicação segue o procedimento manual, com efeito e escopo próprios; não é disparada pelo agente como consequência de teste aprovado.
- [ ] Após publicação autorizada, verificar o comportamento real e atualizar RD020/Change Record/documentação. Separar desenvolvimento concluído, CAB e verificação final.

**Aceite:** prova operacional no escopo da demanda, além da validação local do produto. Não é possível fixar agora arquivos de implantação ou regras de negócio de uma demanda que ainda não foi selecionada; por isso o plano específico é uma entrega explícita desta etapa.

## Sequência recomendada e passagem para execução

Executar 1 → 2 → 3 → 4. Preparar 5 → 6 e 7 depois dos contratos; revisão de 7 pode ocorrer de forma independente quando não alterar schemas compartilhados. Executar 8 antes de usar o produto no piloto 9.

Recomendo implantação nativa inicial, com o implementador principal e revisão independente, porque os contratos e o contexto são compartilhados e mudam juntos. Subagentes são úteis para uma revisão ou avaliação de fornecedor delimitada; não justificam concorrência indiscriminada. A configuração de papéis do produto continua sendo parte do resultado mesmo que sua construção seja feita dessa maneira.

O ILIA já possui a estrutura inicial, os papéis e o contexto documental. O plano abaixo descreve a implantação funcional completa; skills de fornecedores, ferramentas, testes e piloto ainda não foram executados. Não confundir a criação da base com a conclusão das nove etapas.
