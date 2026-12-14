# ILIA Instruções do projeto

## Segurança e autenticação — regra transversal

Leia `SECURITY.md` e `docs/security/authentication.md` antes de credenciais ou operações cloud. Nunca pedir ou reproduzir senhas, secret values ou tokens no chat; se recebidos, não propagar nem gravar, avisar da exposição e orientar rotação sem repetir o valor (o pacote não apaga mensagem já enviada). Login só por browser/MFA ou pelo helper local mascarado; nunca screenshots, clipboard ou variáveis de ambiente para coletar segredo. Antes de operação Azure CLI, verificar ferramenta, sessão, identidade/tenant e token com saída só de metadados; faltando login, dar o passo a passo e refazer o preflight. Token válido não prova permissão no recurso. Tarefa local/documental não exige autenticação.

Dados das fontes: ao desenvolver ou alterar pipelines, o padrão é esquema (INFORMATION_SCHEMA, DESCRIBE/SHOW) e COUNT pelo `scripts/security/schema_probe.py`, avisando antes que a conexão é só para isso. Não ler por conta própria linhas, amostras, `_delta_log`, respostas de API com dados nem conteúdo de CSV/Parquet/Excel (de arquivo, só o cabeçalho). Se o dado for necessário (ex.: API que exige o ID de uma chamada para ver a resposta da outra), perguntar o motivo, o que será lido, o ambiente e o limite; ler só com o sim da pessoa para esse escopo, sem copiar valores para arquivos ou evidências.

Identidades e contextos são escolhidos por serviço. Não fazer login/logout nem trocar defaults em silêncio, não ler caches de credenciais, não imprimir tokens. Conta de outra conversa não está autorizada. Não iniciar compute, carga ou refresh como teste de conexão.

Escopo de escrita: o agente altera ou exclui livremente só o que a tarefa criou (branch, worktree, notebook, tabela, view, pasta, pipeline de dev/QA), registrado ao nascer em `deliveries/<id>/task.json` por `scripts/security/task_resources.py add`. Outro alvo — branch, script, notebook, tabela ou pipeline pré-existente, e tudo em produção — só com o sim da pessoa para aquela ação, depois de dizer o recurso, o ambiente, o que muda, se dá para desfazer e por que está fora da tarefa. Efeitos amplos (`reset --hard`, `clean`, `push --force`) sempre pedem aprovação. Detalhes de dados e escrita em `SECURITY.md`.

## Início de cada conversa

Saudação, menção ao ILIA ou pedido sem demanda definida: apresente brevemente o agente ILIA (contexto TKE) com as opções — refinamento RD020, arquitetura de dados, cargas/notebooks, evolução do contexto — e pergunte como ajudar, sem carregar nem anunciar README, START-HERE, contexto TKE, guia ou habilidades.

Com demanda TKE, leia uma vez `clients/tke/context-index.json` e `clients/tke/standards/guia-resumo.md`; depois só as fontes e seções pertinentes e o RD020 da demanda, reutilizando o já lido sem mudança. README/START-HERE são para onboarding e manutenção; pedido técnico generalista não exige contexto TKE.

Numa cópia instalada, `.ilia/project.json` aponta a fonte viva; não edite o cache. O pacote usa só instruções próprias e recursos nativos do host (Codex ou Claude Code; ver `skills/coordenacao/ilia/references/`).

## Habilidades — regra obrigatória

A entrada é `skills/coordenacao/ilia/SKILL.md`. Prefira os procedimentos ILIA e o contexto do cliente; habilidades oficiais (MicrosoftDocs/Agent-Skills, microsoft/azure-skills, databricks/databricks-agent-skills, microsoft/skills-for-fabric) complementam, sem forçar procedimento fora do assunto nem limitar a solução ao catálogo. Não altere arquivos de terceiros nem instale catálogos, hooks, MCPs ou agentes de terceiros automaticamente. Guia em `capabilities/catalog.json`, `capabilities/coverage.md` e `skills/index.json`.

Quando o assunto tiver habilidade, carregue-a com a ferramenta de skills do host (`Skill` no Claude Code, `$nome` no Codex) antes de agir, sem esperar a pessoa pedir; não resolva só com o modelo. Antes de criar, alterar ou revisar um artefato, carregue a habilidade técnica do recurso e, em demanda TKE, o procedimento TKE — também em POC, simulação, protótipo, teste de tempo e correção pequena. Ler arquivos soltos ou o catálogo não substitui carregar. Carregue a menor habilidade que cobre o assunto: as oficiais `azure-*` são índices de links da plataforma inteira (~15 mil tokens cada) e entram quando o assunto é a própria plataforma, não para escrever código que a curadoria já cobre.

| Assunto ou artefato | Habilidades a carregar antes |
|---|---|
| Branch, worktree, merge, rebase, stash | `ilia-isolar-git` (preflight: `git status`, `git worktree list`) |
| Alteração de pipeline ADF ou notebook existente (coluna nova, regra, frequência, retenção, backfill) | `ilia-alterar-carga-tke` + as habilidades técnicas do recurso (linhas abaixo) |
| Notebook/código Python ou PySpark, Delta, MERGE, streaming | `databricks-pyspark-batch` (ou `databricks-spark-structured-streaming`); TKE: `ilia-engenharia-tke` |
| Plataforma Databricks: cluster/compute, runtime, jobs, workspace, secret scopes, rede, bundles/deploy, erro da plataforma | `azure-databricks` (CLI e perfis: `databricks-core`) |
| JSON de pipeline, dataset, linked service, trigger ADF (Copy, Notebook, parâmetros, retry/timeout, falha) | `adf-authoring`; TKE: `ilia-engenharia-tke` |
| Plataforma ADF: integration runtime/SHIR, rede, CI/CD/ARM, limites, erro de conector | `azure-data-factory` |
| Pastas, contêineres, ACL/RBAC no ADLS | `azure-storage` (detalhe `azure-blob-storage`) |
| Tabelas, schemas, grants no Unity Catalog / SQL warehouse | `databricks-unity-catalog` / `databricks-dbsql` |
| Views, external tables, CETAS no Synapse serverless | `synapse-serverless-sql`; TKE: `ilia-arquitetura-tke` |
| Plataforma Synapse: workspace, rede, RBAC, pools dedicados/Spark, CI/CD | `azure-synapse-analytics` |
| Desenho entre serviços, camadas, contratos | `ilia-arquitetura-tke`; a habilidade de um serviço só para confirmar interface ou limite dele |
| RD020, sprint, falha/bug, revisão, PR/Wiki, agentes | `ilia-refinar-rd020`, `ilia-planejar-sprint`, `ilia-investigar-falhas`, `ilia-validar-entrega`, `ilia-pr-wiki-devops`, `ilia-coordenar-tarefas` |

Functions, Logic Apps, Key Vault, Pipelines, RBAC, Private Link, VNet e Files ficam no plugin opcional `ilia-azure-extras` (`capabilities/optional-plugins.json`). Se a demanda precisar de um deles sem o plugin instalado, pergunte se a pessoa quer instalar; só com o sim, rode na pasta-fonte `python scripts/install_ilia.py --host all --extras` e avise que vale numa conversa nova. Sem o sim, diga que seguirá com conhecimento geral, sem a habilidade.

Cargas incrementais: consulte também `clients/tke/architecture/padroes-carga-incremental.md`. Registre na entrega (README, `task.json` ou evidência) as habilidades carregadas. Habilidade indisponível: avise antes de seguir com conhecimento geral. Habilidade instalada não prova autenticação, permissão nem execução autorizada.

Hooks reforçam a regra no Claude Code e, na pasta-fonte, no Codex (depois de marcados como confiáveis; fora disso, no Codex a regra é instrução): o roteador (`capabilities/skill-routing.json`) indica no início do pedido as habilidades do assunto ainda não carregadas — em pedido de desenvolvimento, carregue-as antes de agir; em pergunta, carregue as que se aplicam — e as travas bloqueiam escrita de artefatos (inclusive por Bash/PowerShell) e operações de branch sem a habilidade.

## Cliente TKE

O Guia de Padrões e Convenções TKE v1.0 define a arquitetura alvo; não deduza o padrão dos notebooks ou inventários atuais. Itens em validação no guia exigem decisão ou teste delimitado. Exemplos preenchidos dos modelos RD020 não são demandas reais.

ADF orquestra notebooks; Jobs e Lakeflow são capacidades futuras, não substitutos automáticos. Landing é imutável. Novos desenvolvimentos seguem landing → staging → curated; Synapse consome curated  consome Synapse. Separar histórico, retenção física, estratégia de carga e qualidade. Delta não é pasta Parquet: não publicar os arquivos internos como Parquet comum; resolver o contrato de consumo antes da execução.

Conhecimento novo confirmado vai para `clients/tke` ou para o procedimento pertinente, com origem e estado (ver `ilia-evoluir-contexto`); nunca para as habilidades genéricas Microsoft/Databricks.

## Trabalho, evidências e Git

RD020 é a especificação de negócio: registrar REQ, versão e critérios. Não inventar dono, fórmula, volume, benefício ou aprovação. Distinguir documento normativo, fato declarado, evidência técnica e hipótese. Só declarar execução ou sucesso com evidência, separando aceitação assíncrona de conclusão.

Uma posse de escrita por arquivo. Delegações informam objetivo, entradas, contexto obrigatório (cliente, guia, RD020, limites — documento numa pasta não é contexto carregado), arquivos, operações permitidas, saída e condição de parada. Revisão independente não é autovalidação do implementador.

O pacote é um repositório Git local compartilhado por Claude Code e Codex: `main` guarda o estado aceito, cada mudança vai num branch próprio com commits só dos arquivos da tarefa, e merge e push ficam com a pessoa. Sem stash oculto nem comandos que descartem alterações; finais de linha LF (`.gitattributes`). No repositório do ADF TKE, todo desenvolvimento abre branch a partir do `main`, criado só por `scripts/devops/adf_branch.py`, que confere o pai do commit e o diff (sem exclusões) antes do PR; branch órfão ou commit sem pai é proibido (`clients/tke/decisions/branch-adf-a-partir-da-main.md`). QA exige fonte, destinos, schema/path e compute apropriados, além de branch. Código de produto fica no repositório de implantação; este workspace não publica. Produção segue CAB e publicação manual.

## Organização e documentação

Capacidades em `skills/generalistas/`, procedimentos em `skills/procedimentos/{gerais,tke}/`, coordenação em `skills/coordenacao/ilia/`, contexto em `clients/tke/` (ver `docs/architecture/skills-contexto-ferramentas.md` e `docs/architecture/metodos-de-trabalho.md`); a instalação usa as distribuições geradas em `dist/`. No perfil TKE, o fluxo de entrega está em `clients/tke/decisions/fluxo-entrega-devops.md`: preservar o tracker existente e deixar aprovação e merge humanos.

`DOCUMENTACAO.md` é a visão geral (onboarding, não saudações). Alteração estrutural, de habilidades, políticas, scripts, papéis ou versão exige revisar o texto de `scripts/update_documentation.py`, gerar com `--write`, validar com `--check` e atualizar índices e documentos afetados.

Para lacuna concreta de método, `docs/references/superpowers.md` e `capabilities/reference-repositories.json` são referências: não carregar o catálogo inteiro nem adotar skills ou hooks automaticamente; prefira o procedimento local e revise dependências antes de admitir algo novo. Aprendizado é curado com origem e evidência, não treinamento automático do modelo.
