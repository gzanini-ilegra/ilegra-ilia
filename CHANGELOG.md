# 0.7.2 — 2026-11-13

Branch do ADF sempre a partir do main.

- **Regra TKE** ([decisão](clients/tke/decisions/branch-adf-a-partir-da-main.md)): todo desenvolvimento no repositório do ADF abre branch a partir do `main`; branch órfão ou commit sem pai é proibido. Origem: PR 1440, em que um commit criado pela API de pushes sem `parents` fazia o PR excluir todo o factory (abandonado; refeito no PR 1441).
- **`scripts/devops/adf_branch.py`**: único caminho para criar branch e commit no repo do ADF. Põe o commit atual do `main` como pai, confere pai, diff só com os arquivos enviados, nenhuma exclusão e 0 commits atrás, e só então abre o PR (sem revisores, auto-complete ou voto).
- **Hook `guard_git.py`**: bloqueia sempre `--orphan` e o uso da API de pushes fora do script, inclusive em arquivo escrito pelo agente (também nos matchers de Write/Edit/apply_patch).
- **Procedimentos**: `ilia-isolar-git`, `ilia-pr-wiki-devops`, `ilia-engenharia-tke` e `AGENTS.md` passam a exigir a conferência de pai e diff antes de PR.

# 0.7.1 — 2026-11-13

Revisão de redundância e custo de tokens.

- **Curadorias de Data Factory e Synapse serverless**: novas habilidades generalistas `adf-authoring` (JSON de pipeline, dataset, linked service, trigger, Copy e Notebook activity, retry/timeout, falha propagada) e `synapse-serverless-sql` (views sobre Delta/Parquet, external tables Parquet, credenciais, tipos, custo), sintetizadas da documentação oficial Microsoft Learn, sem regra de cliente. `AGENTS.md`, `ilia-engenharia-tke`, `ilia-alterar-carga-tke` e a coordenação passam a exigi-las para escrever esses artefatos; `azure-data-factory` e `azure-synapse-analytics` ficam para a plataforma (novas regras `adf-plataforma` e `synapse-plataforma` no roteador). A trava aceita a curadoria ou o índice para JSON do ADF e a curadoria serverless para SQL.
- **Menor habilidade que cobre o assunto**: código PySpark carrega só `databricks-pyspark-batch`; `azure-databricks` (índice de ~15 mil tokens) fica para cluster, runtime, jobs, secrets, rede e deploy (nova regra `databricks-plataforma` no roteador). Arquitetura carrega a habilidade de um serviço só para confirmar interface ou limite; PR/Wiki, só a da operação em curso.
- **Carregamento automático em pedido de desenvolvimento**: o roteador reconhece criar, alterar, corrigir, implementar… (`development` em `skill-routing.json`) e torna obrigatório carregar as habilidades antes de agir; em pergunta, continua sugestão. Regras ampliadas: pipeline de carga/ingestão, dataset do ADF, copy activity, ingestão, external location, tabela registrada.
- **Trava de artefatos sem brechas**: `require_skills.py` também confere notebook/SQL/JSON do ADF/consumo a jusante gravados por Bash/PowerShell e só isenta `skills/`, `scripts/`, `tests/`, `docs/` dentro do próprio pacote (num repositório de produto essas pastas valem).
- **Distribuição**: o build deixa de empacotar `.claude/worktrees/` (checkouts locais de outras tarefas); `dist/ilia` caiu de 17 MB para 8,2 MB.
- **Instruções**: `AGENTS.md` (10,2 → 10,0 mil caracteres), a coordenação `ilia` (10,6 → 9,6 mil) e os 15 procedimentos (~1,7 mil a menos somados: aviso de segurança e bloco "Localizar a fonte") ficaram mais curtos, com as mesmas regras. O `AGENTS.md` passa a dizer que os hooks também valem no Codex na pasta-fonte depois de marcados como confiáveis.
- **Hooks**: lógica comum em `scripts/hooks/hook_common.py` (comando, resposta, falha aberta); o transcript é lido de forma incremental, com cache local, em vez de inteiro a cada chamada. As travas de Bash (`guard_git`, `guard_data_access`, `guard_destructive`) deixam passar busca ou mensagem que só cita o texto (`grep`, `rg`, `Select-String`, `git grep`/`log`/`commit` sem pipe nem substituição de comando); arquivo de dados aberto pela busca continua barrado. Aviso do roteador mais curto.

Alteração de carga com descoberta antes do desenvolvimento.

- **`ilia-alterar-carga-tke`** (procedimento TKE): triagem nova demanda × alteração; descoberta obrigatória (preflight de acesso, leitura de pipeline, notebooks, config, carga, retenção, histórico e consumidores, conferência da origem, hipóteses e testes, matriz de impacto) e decisão explícita de backfill antes do plano. Decisão em `clients/tke/decisions/alteracao-de-carga.md`.
- `ilia-engenharia-tke`, `ilia-refinar-rd020` (modelo de alteração pede os itens da descoberta e o backfill), `ilia-coordenar-tarefas`, coordenação ILIA e os papéis analista, engenheiro, arquiteto e validador incluem a fase de descoberta. Roteamento: regra `alteracao-carga`.
- **Ticket do Jira na Alteração de carga**: enquanto não houver RD020, a demanda parte do link do ticket. `GET /api/jira/ticket` aceita só links do site Jira configurado, lê aquele ticket (título, tipo, estado, responsável, descrição em texto, redigida) pela conexão Atlassian do agente e audita a consulta; o REQ citado preenche o campo e a IA pode extrair a alteração para a pessoa revisar. A descrição mantém as quebras de linha (redação por linha, imagens embutidas retiradas) e a tela sugere pipelines do ADF e dataflows/modelos do consumo a jusante com nomes do título do ticket. No chat, perguntas prontas mostram só o rótulo do botão.
- **SDD no fim da Nova carga e da Alteração de carga** (`web/sdd.js`): as duas partem do RD020, do ticket do Jira ou do preenchimento e terminam em "Gerar SDD", uma especificação técnica para colar no Claude Code ou no Codex, com a fonte de cada informação, [PENDENTE] no que faltar (inclusive respostas que ficaram no padrão da tela), instruções e limites ao agente, critérios de aceite, plano de tarefas, testes, pendências, definição de pronto e anexos. A Nova carga ganhou a leitura do ticket do Jira. Os critérios de pronto/validação da descrição do ticket pré-preenchem os critérios de aceite, e na Alteração de carga com alvo no consumo a jusante a descoberta e o SDD usam itens do consumo a jusante em vez de ADF/Databricks.
- **Dados das fontes**: esquema e COUNT continuam o padrão, mas ler dados deixa de ser proibido em absoluto. Quando for necessário (ex.: API em que uma chamada traz o ID para a outra), o agente pergunta motivo, o que, ambiente e limite, e só lê com o sim da pessoa para aquele escopo, sem copiar valores. O hook `guard_data_access.py` abre a confirmação no Claude Code e bloqueia no Codex (`--codex`).


Dados das fontes: só esquema e contagem.

- **Regra** em `SECURITY.md` e `AGENTS.md`: ao desenvolver pipelines, o agente se conecta às bases só para ler esquema (INFORMATION_SCHEMA, DESCRIBE/SHOW) e fazer COUNT, avisando antes na mensagem que não está buscando dados. Não lê linhas, amostras, `_delta_log` nem o conteúdo de CSV/Parquet/Excel; de arquivo, só o cabeçalho.
- **`scripts/security/schema_probe.py`**: único caminho de conexão (Databricks SQL warehouse já ligado ou DSN ODBC). Recusa antes de conectar o que não for metadado ou COUNT, confere que a contagem voltou como um número e registra cada consulta sem resultado de dados.
- **`scripts/hooks/guard_data_access.py`**: quarto hook, no Claude Code (projeto e plugin) e no Codex. Bloqueia leitura e busca em arquivos de dados, clientes SQL diretos, bibliotecas de leitura, downloads do lake e DAX.
- Testes em `tests/test_data_access.py`. A barreira efetiva continua sendo a identidade do agente sem permissão de leitura de dados, a pedir ao administrador do cliente.

# 0.7.0 — 2026-11-09

Economia de tokens e roteamento de habilidades, seguindo a revisão do projeto:

- **Plugin opcional `ilia-azure-extras`.** O build passa a gerar `dist/ilia-azure-extras` com Files, Functions, Logic Apps, Key Vault, Pipelines, RBAC, Private Link e VNet (`capabilities/optional-plugins.json`). O plugin principal cai de 41 para 32 habilidades e o catálogo fixo de ~4,2 mil para ~2,9 mil tokens, abrindo espaço para as descrições das `ilia-*`. Arquivos oficiais sem alteração; os dois pacotes conferem hashes do upstream. `install_ilia.py --extras` instala o opcional; um opcional já instalado é atualizado em todo refresh. `token_budget.py` mostra os dois catálogos.
- **Pedido de instalação do opcional:** o roteador ganhou regras para os nove recursos do `ilia-azure-extras`. Se o pedido falar de um deles e o opcional não estiver instalado (registro local do Claude Code ou do Codex), o agente pergunta à pessoa e só instala com confirmação; se estiver, aponta `ilia-azure-extras:<habilidade>`. A mesma regra está no AGENTS.md e na coordenação, para valer também onde não há hook.
- **`AGENTS.md` enxuto:** ~2,8 mil → ~2,1 mil tokens, sem regra perdida; a tabela de habilidades ganhou Git, RD020, sprint, falhas, revisão, PR/Wiki e agentes.
- **Hooks no Codex:** `.codex/hooks.json` na pasta-fonte com o roteador e as travas. Os hooks reconhecem a habilidade carregada pelo Codex (leitura do `SKILL.md`, sem contar a lista inicial de caminhos), o `apply_patch` e comandos em lista. Rodam só depois de marcados como confiáveis no Codex.
- **Busca no Jira da plataforma ILIA mais barata:** `claude -p` com `--disable-slash-commands` e `--tools ToolSearch`; contexto por consulta de ~93 mil para ~51 mil tokens, mesmo resultado. O app não muda de comportamento.
- DOCUMENTACAO: a aba Engenharia, já removida do app, saiu do menu descrito.

# 0.6.2 — 2026-11-09

Roteamento de habilidades no Claude Code. Numa sessão real, o catálogo de habilidades chegou ao modelo cortado: a maioria das `ilia-*` aparecia só pelo nome, e habilidades como `ilia-isolar-git` e `databricks-pyspark-batch` deixaram de ser carregadas em tarefas de Git e PySpark. Mudanças:

- `capabilities/skill-routing.json`: assunto do pedido → habilidades a carregar (fonte única).
- `scripts/hooks/skill_router.py` (UserPromptSubmit): injeta uma linha curta com as habilidades do assunto ainda não carregadas. Só aconselha.
- `scripts/hooks/guard_git.py` (PreToolUse em Bash/PowerShell): bloqueia operações de branch e worktree sem `ilia-isolar-git`; leitura e commit passam.
- `require_skills.py`: reconhece `.py` com PySpark fora da pasta de notebooks e evita regex/JSON nas linhas do transcript que não citam habilidades.
- `hooks/hooks.json`: o plugin passa a levar os três hooks para qualquer repositório, inclusive o de implantação onde os notebooks são escritos. Na pasta-fonte, o hook do plugin cede a vez ao hook de projeto.
- Testes em `tests/test_skill_router.py`; AGENTS.md, guia do Claude Code e mapeamento de ferramentas atualizados.

# 0.6.1 — 2026-11-08

Carregar a habilidade técnica do recurso e o procedimento TKE passa a ser obrigatório antes de produzir ou revisar um artefato, inclusive em POC e simulação (AGENTS.md, coordenação `ilia` e `ilia-engenharia-tke`). Novo contexto `clients/tke/architecture/padroes-carga-incremental.md`, com o padrão da carga `E-SALES DB` e o checklist aprendido na simulação BI-12724 (evidência + proposta, não aprovado pelo time).

Hook de projeto no Claude Code (`.claude/settings.json` → `scripts/hooks/require_skills.py`, com testes em `tests/test_skill_gate.py`): bloqueia Write/Edit de notebook Databricks, JSON do ADF, SQL  quando a habilidade técnica do recurso não foi carregada na sessão. O plugin instalado continua sem hooks.

# 0.6.0 — 2026-11-07

Renomeação do projeto de Zanini para ILIA, produto da ilegra: plugin `ilia@ilia-local`, habilidades `ilia-*`, marcador `.ilia/project.json`, `scripts/install_ilia.py`, distribuição `dist/ilia` e cache local em `%LOCALAPPDATA%/ILIA`. A pasta-fonte continua no caminho antigo até ser renomeada fora de uma sessão aberta. Conteúdo das habilidades e regras inalterado.

# 0.5.6 — 2026-11-06

Economia de tokens no Claude Code: bloco `# Compact instructions` no `CLAUDE.md`, modelo por papel em `.claude-plugin/agent-models.json` (o build aplica aos subagentes `agents/*.md` e o validador confere), `scripts/token_budget.py` para estimar o custo fixo de contexto e seção de economia de tokens em `docs/claude-code.md`. As regras compartilhadas (entrada leve, carregamento progressivo, contexto mínimo) não mudaram; a frase sobre escolha de modelo em ilia-coordenar-tarefas foi ajustada.

# 0.5.5 — 2026-11-06

Suporte ao Claude Code além do Codex, no modelo multiplataforma do Synthesis: manifesto `.claude-plugin/` e marketplace local, `CLAUDE.md` que importa `AGENTS.md`, notas de mapeamento de ferramentas por plataforma, subagentes `agents/*.md` gerados no build a partir de `.codex/agents/*.toml` (fonte única), validação do manifesto Claude e `install_ilia.py --host`. Nenhum hook ou MCP adicionado; conteúdo das skills inalterado.

Complemento: guia do Claude Code (`docs/claude-code.md`) e atualização automática da instalação quando os arquivos-fonte mudam (`scripts/auto_refresh.py` e `scripts/install_auto_refresh.ps1`), sem alterar a versão.

# 0.5.3 — 2026-11-06

Corrige contrato de entrega: preparar notebook operacional e diferente de executar/publicar no ambiente oficial. Simuladores nao substituem implementacao solicitada. Atualiza procedimento TKE e curadoria PySpark, preservando habilidades oficiais; registra correcoes GUS com escopo e origem.

# 0.5.2 — 2026-11-06

Adiciona habilidade generalista curada databricks-pyspark-batch com fontes oficiais e limites de versao, tuning, Delta e testes. Atualiza roteamento, catalogo, indice e documentacao; preserva skills upstream.

# Histórico do ILIA

## 0.1.0 — 2026-11-06

- Pacote local invocável com cinco habilidades de procedimento TKE e uma de coordenação.
- Leitura inicial de README e contexto TKE por instruções do projeto.
- Fonte viva separada do cache instalado e procedimento para evolução contextual.
- Catálogo de fornecedores separado; capacidades oficiais não foram alteradas.
