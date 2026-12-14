# ILIA — documentação geral

Versão do pacote: **0.7.2**. Fonte central para consulta técnica, onboarding e apresentação.
## 1. O que é o pacote

ILIA é um pacote local de assistência à engenharia de dados Azure, Databricks e Synapse. A conversa principal coordena capacidades técnicas, procedimentos de trabalho e contexto do cliente. O cliente inicial é a TKE. O pacote usa recursos nativos do host (Codex ou Claude Code); não exige um servidor próprio de agentes.

Invocação: selecione **@ILIA** e descreva o objetivo. Perguntas genéricas usam conhecimento técnico; demandas TKE combinam as capacidades com os procedimentos e documentos pertinentes. Documentação e planejamento não exigem login cloud.

## 2. Arquitetura e responsabilidades

| Camada | Papel | Fonte mantida |
|---|---|---|
| Coordenação | Seleciona habilidades, documentos e etapas | `skills/coordenacao/ilia/` |
| Habilidades generalistas | Capacidades oficiais e curadorias técnicas identificadas | `skills/generalistas/` |
| Procedimentos gerais | Descoberta, SDD, sprint, debug, testes, revisão, PR/Wiki, Git e coordenação paralela | `skills/procedimentos/gerais/` |
| Procedimentos TKE | Refinamento, arquitetura, implementação, BI e manutenção do conhecimento | `skills/procedimentos/tke/` |
| Contexto do cliente | Fatos, regras, padrões, decisões e configuração não secreta | `clients/tke/` |
| Ferramentas e identidade | CLI, SDK, API ou MCP disponíveis e autorizados por operação | Ambiente da pessoa; helpers em `scripts/security/` |
| Entregas | Requisitos, planos e evidências da demanda | `deliveries/` e RD020 referenciado |
| Distribuição | Cópia gerada no formato exigido pelo plugin | `dist/ilia/`; não editar manualmente |

Skill ensina uma tarefa e pode ser generalista ou específica de uma organização. Contexto informa fatos e regras aplicáveis. Ferramenta executa operações; instalar uma skill não instala ferramentas nem concede acesso. A distinção completa está em [Skills, contexto e ferramentas](docs/architecture/skills-contexto-ferramentas.md).

## 3. Organização de pastas

| Pasta ou arquivo | Conteúdo e uso |
|---|---|
| `README.md`, `START-HERE.md` | Entrada rápida e orientação inicial |
| `DOCUMENTACAO.md` | Este documento central |
| `AGENTS.md`, `SECURITY.md` | Instruções do projeto e política transversal de segurança |
| `plugin.json`, `.codex-plugin/`, `.claude-plugin/` | Identidade, versão, ícone e metadados do plugin para Codex e Claude Code |
| `.claude-plugin/agent-models.json` | Modelo de cada subagente no Claude Code (padrão econômico, editável); o build aplica ao gerar `agents/*.md` |
| `CLAUDE.md` | Importa `AGENTS.md` para o Claude Code; instruções únicas para os dois hosts |
| `.agents/plugins/` | Marketplace local que aponta para a distribuição gerada |
| `.codex/agents/` | Seis papéis configurados (fonte única); o build gera `agents/*.md` para o Claude Code; não implica agentes em execução |
| `.ilia/` | Contrato que localiza a fonte viva e o contexto do cliente |
| `skills/generalistas/` | 24 capacidades oficiais, 3 curadorias ILIA (PySpark batch, autoria ADF, Synapse serverless) e 1 método comunitário MIT; origem identificada |
| `skills/procedimentos/gerais/` | Nove procedimentos reutilizáveis de trabalho, autoria ILIA |
| `skills/procedimentos/tke/` | Cinco procedimentos do cliente |
| `skills/coordenacao/` | Habilidade de entrada ILIA |
| `skills/index.json` | Classificação e caminhos de cada habilidade |
| `clients/tke/` | Arquitetura, padrões, negócio, ambiente, decisões e documentos-fonte |
| `capabilities/` | Catálogo, cobertura, proveniência, revisões, hashes e evidências locais |
| `contracts/` | Destino dos contratos estruturados previstos; não presume implementação concluída |
| `deliveries/` | Artefatos das demandas reais, quando houver |
| `.claude/launch.json` | Atalho para abrir o painel no navegador do Claude Code |
| `scripts/` | Build, instalação, validação, documentação, atualização automática, estimativa de contexto e controles locais |
| `tests/` | Testes locais do pacote e dos helpers, com fixtures sintéticas |
| `assets/` | Ícone Z verde e outros recursos visuais do pacote |
| `docs/claude-code.md` | Guia do Claude Code: instalação, uso, atualização automática e solução de problemas |
| `docs/architecture/` | Arquitetura e decisões de organização |
| `docs/security/` | Autenticação assistida e instruções operacionais de segurança |
| `docs/plans/` | Evolução planejada; itens previstos não são funcionalidades implantadas |
| `docs/research/` | Pesquisa e evidências históricas; consultar datas e estado |
| `docs/documentation-state.json` | Revisões documentadas, usadas para detectar desatualização |

## 4. Todas as habilidades

As descrições abaixo explicam a finalidade de cada habilidade. O SKILL.md correspondente contém as instruções completas; o catálogo registra origem, revisão e limitações. Não se carrega todo o conteúdo de todas as habilidades em cada solicitação.

### Coordenação (1)

| Habilidade | Finalidade e quando usar |
|---|---|
| [ilia](skills/coordenacao/ilia/SKILL.md) | Coordenação: selecionar capacidade técnica, procedimento e contexto necessários à demanda. |

### Capacidades generalistas oficiais (21)

| Habilidade | Finalidade e quando usar |
|---|---|
| [azure-blob-storage](skills/generalistas/azure-blob-storage/SKILL.md) | Blob e ADLS: organização, acesso, desempenho, segurança e operação do armazenamento. |
| [azure-data-factory](skills/generalistas/azure-data-factory/SKILL.md) | Índice da plataforma Data Factory: integration runtime/SHIR, conectores, rede, segurança, limites, diagnóstico e CI/CD; o JSON dos artefatos usa a curadoria adf-authoring. |
| [azure-databricks](skills/generalistas/azure-databricks/SKILL.md) | Índice da plataforma Azure Databricks: compute, runtime, jobs, segurança, configuração e integrações; código PySpark usa a curadoria databricks-pyspark-batch. |
| [azure-devops](skills/generalistas/azure-devops/SKILL.md) | Organizações e projetos Azure DevOps, integrações, permissões e administração. |
| [azure-files](skills/generalistas/azure-files/SKILL.md) | Compartilhamentos SMB/NFS e Azure File Sync: acesso, configuração e operação. |
| [azure-functions](skills/generalistas/azure-functions/SKILL.md) | Funções, triggers, bindings, identidade, configuração e implantação de código serverless. |
| [azure-key-vault](skills/generalistas/azure-key-vault/SKILL.md) | Gestão técnica de referências a segredos, chaves e certificados; acesso e integração segura. |
| [azure-logic-apps](skills/generalistas/azure-logic-apps/SKILL.md) | Workflows de integração, conectores, tratamento de falhas e configuração Logic Apps. |
| [azure-pipelines](skills/generalistas/azure-pipelines/SKILL.md) | CI/CD em YAML, agentes, triggers, validação e diagnóstico de pipelines de entrega. |
| [azure-private-link](skills/generalistas/azure-private-link/SKILL.md) | Private endpoints, DNS e conectividade privada com serviços Azure. |
| [azure-rbac](skills/generalistas/azure-rbac/SKILL.md) | Papéis, escopos e condições de autorização Azure; diagnóstico de acesso. |
| [azure-repos](skills/generalistas/azure-repos/SKILL.md) | Git, branches, pull requests, políticas e controles de repositórios Azure Repos. |
| [azure-storage](skills/generalistas/azure-storage/SKILL.md) | Entrada geral de Storage, incluindo Data Lake Gen2, CLI/SDK e referências por serviço. |
| [azure-synapse-analytics](skills/generalistas/azure-synapse-analytics/SKILL.md) | Índice da plataforma Synapse: workspace, rede, segurança, pools dedicados e Spark, Synapse Link e CI/CD; views e external tables serverless usam a curadoria synapse-serverless-sql. |
| [azure-virtual-network](skills/generalistas/azure-virtual-network/SKILL.md) | VNets, sub-redes, rotas, peering, NSGs e integração de rede. |
| [databricks-core](skills/generalistas/databricks-core/SKILL.md) | Entrada de CLI Databricks, versões, perfis e autenticação explicitamente selecionada. |
| [databricks-dbsql](skills/generalistas/databricks-dbsql/SKILL.md) | SQL Databricks, modelagem, recursos avançados, padrões e warehouses. |
| [databricks-docs](skills/generalistas/databricks-docs/SKILL.md) | Localização de documentação Databricks quando o assunto exige referência adicional. |
| [databricks-python-sdk](skills/generalistas/databricks-python-sdk/SKILL.md) | SDK Python, REST e Databricks Connect para desenvolvimento programático. |
| [databricks-spark-structured-streaming](skills/generalistas/databricks-spark-structured-streaming/SKILL.md) | Streaming Spark, checkpoints, watermarks, joins, MERGE e desempenho. |
| [databricks-unity-catalog](skills/generalistas/databricks-unity-catalog/SKILL.md) | Governança, privilégios, catálogos, external locations, volumes e observabilidade UC. |

### Capacidades generalistas curadas pelo ILIA (3)

| Habilidade | Finalidade e quando usar |
|---|---|
| [databricks-pyspark-batch](skills/generalistas/databricks-pyspark-batch/SKILL.md) | Curadoria ILIA de fontes oficiais para Python/PySpark batch: plano, custo, gravacao seletiva Delta, idempotencia e testes. Nao e skill oficial upstream. |
| [adf-authoring](skills/generalistas/adf-authoring/SKILL.md) | Curadoria ILIA da documentação oficial para escrever JSON do Data Factory: pipeline, dataset, linked service, trigger, Copy e Notebook activity, retry/timeout e falha propagada. Não é skill oficial upstream. |
| [synapse-serverless-sql](skills/generalistas/synapse-serverless-sql/SKILL.md) | Curadoria ILIA da documentação oficial para consumo no Synapse serverless: views sobre Delta/Parquet, external tables Parquet, credenciais, tipos e custo. Não é skill oficial upstream. |

### Método de terceiros admitido (1)

| Habilidade | Finalidade e quando usar |
|---|---|
| [dispatching-parallel-agents](skills/generalistas/dispatching-parallel-agents/SKILL.md) | Método Superpowers (MIT) para dividir domínios independentes, fornecer contexto focado e integrar resultados; coordenação ILIA avalia custo e escopo. |

### Procedimentos gerais de trabalho (9)

| Habilidade | Finalidade e quando usar |
|---|---|
| [ilia-conduzir-sdd](skills/procedimentos/gerais/ilia-conduzir-sdd/SKILL.md) | Planejar e executar por especificação — Conduza SDD: esclarecer especificação, mapear critérios para contratos, plano, tarefas, implementação e evidências. Use em alterações que precisam de rastreabilidade; RD020 continua sendo a especificação de negócio TKE. |
| [ilia-coordenar-tarefas](skills/procedimentos/gerais/ilia-coordenar-tarefas/SKILL.md) | Coordenar agentes e contexto — Avalie complexidade, selecione contexto mínimo e coordene tarefas independentes em agentes/subagentes quando houver benefício. Use para ADF mais notebooks, múltiplos componentes ou trabalho complexo; não promete redução fixa de tokens. |
| [ilia-guiar-demanda](skills/procedimentos/gerais/ilia-guiar-demanda/SKILL.md) | Guiar entendimento e alternativas — Conduza descoberta, brainstorming, explicações e crítica construtiva de uma demanda. Use para entender um problema, comparar caminhos ou fazer perguntas úteis antes de decidir; não exige acesso cloud. |
| [ilia-investigar-falhas](skills/procedimentos/gerais/ilia-investigar-falhas/SKILL.md) | Investigar falhas com evidências — Investigue bugs, erros de CI, pipelines ou notebooks por reprodução e hipóteses verificáveis. Use para diagnosticar antes de corrigir; não dispara reprocessamento ou compute como teste de conexão. |
| [ilia-isolar-git](skills/procedimentos/gerais/ilia-isolar-git/SKILL.md) | Isolar trabalho com Git worktrees — Prepare isolamento Git por branch/worktree para mudanças concorrentes sem perder alterações locais. Use quando separar tarefas ou preservar a árvore atual for útil; não cria worktree para toda edição pequena. |
| [ilia-planejar-sprint](skills/procedimentos/gerais/ilia-planejar-sprint/SKILL.md) | Planejar sprint e dependências — Prepare planejamento de sprint a partir de backlog e capacidade reais, com objetivo, dependências, fatias entregáveis e critérios. Use para planejar/replanejar trabalho; não pressupõe que o backlog esteja em Azure Boards. |
| [ilia-pr-wiki-devops](skills/procedimentos/gerais/ilia-pr-wiki-devops/SKILL.md) | Preparar PR e Wiki no Azure DevOps — Prepare entrega em Git/Azure Repos: PR simples, evidências e documentação de pipelines no Wiki. Use para abrir/atualizar PR ou escrever documentação; aprovação e merge permanecem humanos. |
| [ilia-testar-por-risco](skills/procedimentos/gerais/ilia-testar-por-risco/SKILL.md) | Escolher testes por risco e contrato — Escolha testes e TDD conforme comportamento, contrato e risco, como complemento a SDD. Use em implementação/correção para definir evidência suficiente sem testes artificiais ou repetição sem motivo. |
| [ilia-validar-entrega](skills/procedimentos/gerais/ilia-validar-entrega/SKILL.md) | Validar critérios e revisar mudanças — Valide o que foi implementado contra critérios e evidências, incluindo revisão de código e resposta a feedback. Use antes de declarar uma entrega concluída; revisão independente exige outro avaliador real. |

### Procedimentos TKE (5)

| Habilidade | Finalidade e quando usar |
|---|---|
| [ilia-arquitetura-tke](skills/procedimentos/tke/ilia-arquitetura-tke/SKILL.md) | Planejar integrações e contratos TKE usando o guia e registrando decisões pendentes. |
| [ilia-alterar-carga-tke](skills/procedimentos/tke/ilia-alterar-carga-tke/SKILL.md) | Alterar pipeline ADF ou notebook existente: preflight de acesso, leitura do que existe, conferência da origem, hipóteses, impacto e decisão de backfill antes do plano. |
| [ilia-engenharia-tke](skills/procedimentos/tke/ilia-engenharia-tke/SKILL.md) | Conduzir alterações de cargas, notebooks e SQL com requisitos, limites e evidências. |
| [ilia-evoluir-contexto](skills/procedimentos/tke/ilia-evoluir-contexto/SKILL.md) | Registrar conhecimento e decisões na fonte correta, com origem, escopo e estado. |
| [ilia-refinar-rd020](skills/procedimentos/tke/ilia-refinar-rd020/SKILL.md) | Refinar requisitos, lacunas, critérios e prontidão dos cinco tipos de demanda RD020. |

## 5. Guia de trabalho por especificação

O ILIA orienta entendimento e crítica construtiva com perguntas curtas baseadas no material real. SDD relaciona requisitos e critérios do RD020 a contratos, plano, tarefas e evidências; não impõe um segundo documento de negócio nem uma instalação de framework. TDD é complementar e escolhido por risco. Sprint usa capacidade e prioridade reais, sem inventar pontos, prazos ou donos.

Uma alteração de pipeline ou notebook que já existe não é tratada como demanda nova: antes de qualquer desenvolvimento passa pela descoberta de `ilia-alterar-carga-tke` (preflight de acesso, leitura do que existe, conferência da origem, hipóteses e testes, impacto na lógica, nos usuários e nos dados, e decisão explícita de backfill).

Para ADF e notebook em paralelo, o coordenador define primeiro o contrato, separa arquivos e recursos sob responsabilidade e integra os resultados antes do teste ponta a ponta. Escolhe o menor número útil de agentes e carrega contexto progressivamente. Paralelismo pode gastar mais tokens para trabalho equivalente; não há promessa de economia fixa, medição automática de custo, treinamento do modelo ou isolamento IAM por agente. O índice permite localizar habilidades omitidas do catálogo inicial do host.

Para TKE, o código usa Git no Azure Repos e a documentação das pipelines é preparada para o Wiki existente. O desenvolvimento culmina em PR para revisão humana; abrir PR não autoriza merge/auto-complete nem publicação de produção. O tracker de demandas continua o que a equipe confirmar (REQ/Jira/Boards), sem migração presumida. Antes de criar, trocar, mergear ou remover branches e worktrees, o agente carrega a habilidade `ilia-isolar-git` e segue o preflight dela (status, lista de worktrees, preservação do trabalho não commitado).

Antes de produzir ou revisar um artefato (notebook, pipeline, dataset, tabela, view, modelo ou relatório), o agente carrega pela ferramenta de skills a habilidade técnica do recurso e, em demanda TKE, o procedimento TKE, conforme a tabela do AGENTS.md. A regra vale também para POC, simulação e teste de tempo, e as habilidades carregadas ficam registradas na entrega. Para cargas incrementais TKE, o checklist fica em clients/tke/architecture/padroes-carga-incremental.md. No Claude Code, o plugin e a pasta-fonte trazem cinco hooks (`hooks/hooks.json` e `.claude/settings.json`): o roteador `scripts/hooks/skill_router.py` lê o pedido e indica, numa linha curta, as habilidades do assunto ainda não carregadas, segundo `capabilities/skill-routing.json`, e em pedido de desenvolvimento (criar, alterar, corrigir...) torna obrigatório carregá-las antes de agir; `require_skills.py` bloqueia a escrita de notebook (inclusive `.py` com PySpark), JSON do ADF, SQL sem a habilidade do recurso, também quando gravados por Bash/PowerShell (`>`, `tee`, `Set-Content`), isentando `skills/`, `scripts/`, `tests/` e `docs/` só dentro do próprio pacote; `guard_git.py` bloqueia criar, trocar, mergear ou descartar branches e worktrees sem `ilia-isolar-git` e, sempre, branch órfão (`--orphan`) e branch/commit criado pela API de pushes do Azure DevOps fora de `scripts/devops/adf_branch.py`, o script que cria o branch do ADF a partir do `main` e confere pai e diff (sem exclusões) antes do PR (decisão `clients/tke/decisions/branch-adf-a-partir-da-main.md`); e `guard_data_access.py` bloqueia a leitura de dados das fontes (arquivos de dados, clientes SQL diretos, downloads do lake), deixando só esquema e contagem; e `guard_destructive.py` pede aprovação para alterar ou excluir (Git, SQL, Databricks, az) qualquer alvo fora dos recursos que a tarefa registrou em `deliveries/<id>/task.json` com `scripts/security/task_resources.py`, e sempre para efeitos amplos ou produção. A lógica comum (comando, resposta, falha aberta e leitura incremental do transcript, com cache local) fica em `scripts/hooks/hook_common.py`; busca ou mensagem que só cita o texto (grep, rg, Select-String, `git grep`/`log`/`commit` sem pipe nem substituição de comando) não é interceptada pelas travas de Bash. O roteador existe porque o Claude Code limita o tamanho do catálogo de habilidades: com as descrições longas das habilidades oficiais, as do ILIA podem chegar ao modelo só pelo nome. No Codex, a pasta-fonte traz os mesmos cinco hooks em `.codex/hooks.json` (o Codex detecta a habilidade carregada pela leitura do `SKILL.md`); eles só rodam depois de revisados e marcados como confiáveis em `/hooks` ou Configurações > Hooks. Em outros repositórios, no Codex, a regra continua sendo instrução.

O aprendizado é curado na fonte viva: fato/decisão do cliente com origem e estado em clients/tke, evidência específica na entrega, procedimento reutilizável nas skills próprias. Não transformar observação isolada, sugestão ou fixture em padrão aprovado. Ver [métodos e cobertura](docs/architecture/metodos-de-trabalho.md).

## 6. Papéis de trabalho

| Papel | Quando acionar | Entrega principal |
|---|---|---|
| analista_demanda | Intenção/RD020 ambíguo, escopo ou aceite incompleto | Requisitos com fonte, critérios verificáveis e prontidão por etapa |
| arquiteto_integracao | Mudança entre serviços, schema, formato ou consumidor | Contratos produtor/consumidor, decisões e plano de integração |
| engenheiro_dados | Implementação, bug ou otimização sustentada por evidência | Código no repositório correto e critérios ligados a verificações |
| validador_qualidade | Comprovar comportamento e cobertura do aceite | Critério → cenário → esperado/observado → estado/evidência |
| revisor_tecnico | Avaliar diff, contratos e mecanismos de falha | Achados acionáveis por prioridade e parecer limitado ao escopo |

Cada perfil define missão, acionamento, entradas mínimas, método, autonomia, interfaces, saída, condição de conclusão e um exemplo de intervenção. O contrato comum pede objetivo, fontes/versões, arquivos sob responsabilidade, operações permitidas e devolutiva com estado, evidência e próxima ação. Lacunas delimitam a parte dependente; não impedem trabalho independente. Consulte [contratos dos perfis e passagem de trabalho](docs/architecture/perfis-agentes.md).

O validador verifica comportamento observado contra critérios; o revisor examina o mecanismo e o diff. A coordenação permanece na conversa principal e aciona somente os papéis necessários, sem uma sequência obrigatória. Revisão independente requer avaliador distinto do implementador.

Esses papéis são configurações nativas, não novas identidades ou permissões. Os arquivos seguem na distribuição, mas sua presença no plugin não comprova descoberta/carregamento pelo host em qualquer pasta, execução paralela ou revisão realizada. A coordenação deve fornecer as instruções pertinentes ao agente efetivamente acionado e verificar o suporte da sessão.

## 7. Arquitetura de dados TKE e fluxo de entrega

Fluxo alvo documentado: fontes → ADF/SHIR ou integração aprovada → ADLS 01-landing → notebooks Databricks → 02-staging → qualidade/regras de negócio → 03-curated → contrato de publicação Synapse. Landing é preservada; QA e Produção usam contas distintas e caminhos relativos equivalentes. Histórico, incrementalidade e retenção dependem da demanda.

Esse é o padrão alvo, não evidência de implantação. A adoção de Unity Catalog, a compatibilidade do contrato Delta/Synapse e componentes previstos de qualidade/logs exigem as decisões e validações documentadas. Uma pasta Delta não deve ser publicada como Parquet avulso. Jobs/Lakeflow não substituem automaticamente ADF no perfil corrente.

A demanda segue: RD020 e critérios → refinamento → plano e contratos → implementação/revisão → QA delimitado → validação de negócio → CAB → publicação manual → verificação. Desenvolvimento concluído não comprova publicação ou aceite. Consulte o [fluxo alvo TKE](clients/tke/architecture/fluxo-alvo.md) e o [plano de evolução](docs/plans/ilia-implantacao.md).

## 8. Segurança e experiência de autenticação

Regras completas em [SECURITY.md](SECURITY.md), aplicáveis à coordenação, procedimentos e papéis. Nunca solicitar senhas, secret values ou tokens no chat. Um segredo já enviado não pode ser apagado pelo pacote; não propagá-lo e orientar rotação. A política é instrucional, e os controles locais são complementares a IAM, sandbox e controles organizacionais.

Antes de uma operação Azure CLI, verificar instalação, sessão, conta/tenant/subscription e aquisição de token com retorno somente de metadados. Se faltar autenticação, orientar browser/MFA e refazer o preflight; autenticação não comprova autorização no recurso. Não exigir login em demandas apenas documentais. Veja [autenticação assistida](docs/security/authentication.md).

Ao desenvolver ou alterar pipelines, o padrão é ler só esquema e fazer contagens, pelo `scripts/security/schema_probe.py`, avisando antes na mensagem a base e que a conexão é só para isso; de arquivo, só o cabeçalho. Ler dados (linhas, amostras, conteúdo de arquivo, resposta de API) não é proibido em absoluto: quando o esquema não basta, por exemplo uma API em que uma chamada traz o ID para a outra, o agente pergunta antes o motivo, o que vai ler, o ambiente e o limite, e só lê com o sim da pessoa para esse escopo, sem copiar valores para arquivos, commits ou evidências. O hook `scripts/hooks/guard_data_access.py` intercepta leituras de arquivos de dados, clientes SQL diretos, downloads do lake : no Claude Code abre a confirmação para a pessoa aprovar ou recusar; no Codex bloqueia. A barreira efetiva é a identidade usada pelo agente e as permissões concedidas pelo cliente.


## 9. Fonte, build e instalação

Edite a fonte viva apontada em `.ilia/project.json`. Não mantenha alterações no cache instalado ou em `dist/ilia`. As pastas agrupadas são convertidas pelo build para diretórios de habilidades diretamente sob skills/, preservando os bytes upstream e traduzindo referências do projeto. Checkouts locais em `.claude/worktrees/` ficam fora do pacote. As habilidades pertencem ao plugin, sem depender de cópias globais.

Na raiz do projeto:

```powershell
python scripts/update_documentation.py --write
python scripts/validate_plugin.py
python -m unittest discover -s tests -v
python scripts/install_ilia.py --refresh
```

Atualização de skills/manifests exige versão coerente nos dois manifestos e refresh. O instalador valida fonte e documentação, executa testes, gera/valida a distribuição e atualiza somente ilia@ilia-local. Novas conversas carregam o pacote atualizado; se necessário, reinicie o aplicativo para atualizar o seletor. Detalhes em [instalação e manutenção](docs/plugin-ilia.md).

**Plugin opcional.** O build gera dois pacotes: `dist/ilia`, instalado sempre, e `dist/ilia-azure-extras`, com nove habilidades oficiais Azure auxiliares e raras nas demandas TKE (Files, Functions, Logic Apps, Key Vault, Pipelines, RBAC, Private Link, VNet), listadas em `capabilities/optional-plugins.json`. Elas saíram do plugin principal porque o catálogo de habilidades tem limite de tamanho e suas descrições longas empurravam para fora as descrições das `ilia-*`. Os arquivos continuam em `skills/generalistas`, com hash conferido. Ninguém precisa lembrar disso: quando um pedido fala de um desses recursos e o opcional não está instalado, o roteador de habilidades avisa o agente, que pergunta à pessoa se quer instalar e só roda `python scripts/install_ilia.py --host all --extras` com a confirmação dela. Um opcional já instalado é atualizado em todo refresh.

**Claude Code e atualização automática.** `python scripts/install_ilia.py --host claude` (ou `--host all`) instala o mesmo pacote no Claude Code; o guia completo, com uso e solução de problemas, está em [ILIA no Claude Code](docs/claude-code.md). Para não repetir os comandos acima a cada mudança, `scripts/install_auto_refresh.ps1` registra uma tarefa agendada do Windows que executa `scripts/auto_refresh.py`: quando arquivos da fonte mudam e ficam 60 segundos sem edição, ela regenera esta documentação e roda o refresh. Log e estado ficam em `%LOCALAPPDATA%/ILIA/auto-refresh/`, fora do projeto. A automação não troca a versão, falha de forma registrada se uma habilidade nova não tiver resumo neste gerador e só tenta de novo após uma nova edição. Para economizar tokens no Claude Code (compactação orientada no `CLAUDE.md`, modelo por papel e medição com `scripts/token_budget.py`), veja a seção de economia de tokens do mesmo guia.


## 10. Manutenção obrigatória desta documentação

Em qualquer alteração de estrutura, habilidade, papel, política, helper, dependência ou versão, revisar esta visão geral e os documentos especializados afetados antes de encerrar a entrega. O inventário e a revisão das fontes são gerados por `scripts/update_documentation.py`; novas habilidades exigem descrição e classificação no índice e no gerador.

O comando --check compara a documentação com as revisões atuais. O validador bloqueia a instalação se a documentação da fonte estiver desatualizada. A geração recompõe este documento a partir do texto mantido no gerador e dos índices: editar as seções narrativas em `scripts/update_documentation.py`, depois executar --write. Revisar o conteúdo gerado; regenerar não comprova que uma descrição humana está semanticamente correta. As evidências voláteis de instalação/verificação ficam fora da assinatura para evitar ciclos.

## Biblioteca de métodos para consulta

O [catálogo Superpowers](docs/references/superpowers.md) identifica habilidades, casos de uso, correspondências locais e situação de instalação. A consulta foi registrada por revisão em `capabilities/reference-repositories.json`. Apenas dispatching-parallel-agents está instalada; as demais são referências para avaliação futura, sem instalação automática ou adoção do framework inteiro.

## 11. Estado e limites atuais

Disponíveis: habilidades de engenharia e procedimentos no pacote, cinco papéis configurados, contexto documental TKE, proveniência com hashes, contrato de entrega operacional separado da permissao de execucao, fonte organizada, build/instalação, validações locais, política de segurança, preflight e helper de entrada local. As capacidades técnicas podem exigir ferramentas, versões e permissões adicionais por operação.

Ainda dependem de evolução ou prova operacional: contratos/validadores de negócio completos, piloto de demanda real, homologação cloud e decisões técnicas pendentes do guia.

Referências atuais: [cobertura](capabilities/coverage.md), [catálogo](capabilities/catalog.json), [revisões e hashes upstream](capabilities/upstream.lock.json), [contexto TKE](clients/tke/README.md), [segurança](SECURITY.md). Documentos de pesquisa e desenho anteriores são mantidos como histórico e podem descrever fases anteriores; esta visão geral identifica o estado vigente.
