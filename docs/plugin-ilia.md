# Plugin ILIA

> Atualização de 06/11/2026 — habilidades generalistas: 24 habilidades oficiais Microsoft/Databricks foram instaladas em `skills/` do pacote ILIA, separadas das cinco habilidades de procedimento TKE e uma de coordenação do plugin. A situação atual está em `capabilities/coverage.md`, `capabilities/catalog.json` e `capabilities/upstream.lock.json` na raiz ILIA. Trechos anteriores sobre fornecedores ainda não instalados descrevem o estado anterior; contratos, validadores e piloto não foram concluídos por esta instalação.


Pacote local privado, versão 0.3.0. Entrada no seletor: **ILIA**. O plugin contém habilidades de procedimento do cliente, referências e o contexto TKE. Nenhum MCP, hook executável ou login cloud é exigido por este pacote.

## Como invocar

- Mencione `@ILIA` no seletor e descreva o objetivo.
- Na pasta ILIA, o Codex carrega AGENTS.md como orientação de projeto; ele orienta uma entrada leve para saudações e leitura do contexto quando houver uma demanda específica. A menção não é necessária para toda conversa do projeto. A leitura segue as instruções do agente, não um hook que executa código oculto.

## Fonte e cópia instalada

O marketplace local aponta para a raiz do ILIA. O Codex instala uma cópia no cache. `.ilia/project.json` informa a pasta fonte para as habilidades: documentos e mudanças devem usar a fonte viva, sem se perder no cache. Esse arquivo é do projeto, não um formato nativo do Codex.

## Instalar ou atualizar

No terminal, a partir da pasta ILIA:

```powershell
python scripts/install_ilia.py
```

Após modificar habilidades ou manifestos, alinhe a versão nos dois manifestos, valide e atualize:

```powershell
python scripts/validate_plugin.py
python scripts/install_ilia.py --refresh
```

O instalador só gerencia `ilia@ilia-local`. Ele não desinstala outras dependências. A atualização troca a cópia instalada, sem excluir a fonte. Documentos contextuais lidos da fonte viva não precisam de reinstalação para serem consultados novamente; mudanças nas instruções das skills instaladas precisam de refresh e nova conversa.

Reinicie o aplicativo se o seletor não refletir uma instalação/remoção. Conversas já abertas podem conservar instruções carregadas anteriormente; valide o comportamento em uma nova conversa no projeto.

## Manutenção

Regras de negócio, arquitetura e decisões TKE evoluem em `clients/tke`. Procedimentos reutilizáveis do cliente evoluem em `skills/procedimentos/tke/ilia-*`. Mantenha fontes, estado de validação e registro de mudanças. Habilidades oficiais Microsoft/Databricks são dependências separadas, atualizadas com revisão, não reescritas para o cliente. Originais em `sources` permanecem íntegros.

O pacote é local e contém documentos internos. Esta instalação não publica nem envia o projeto para um marketplace público.

## Conteúdo do pacote 0.2.0

O pacote contém 30 habilidades: 24 oficiais generalistas e 6 contextuais TKE. A instalação não depende de cópias em `.codex/skills`. Os recursos oficiais e suas licenças acompanham o plugin em `skills/`, e os documentos comuns do consumo a jusante ficam em `common/`. Origem, revisão e hashes estão em `capabilities/upstream.lock.json`.

Organização atual: capacidades em `skills/generalistas/`, procedimentos TKE em `skills/procedimentos/tke/`, coordenação em `skills/coordenacao/ilia/` e contexto declarativo em `clients/tke/`. Consulte `skills/index.json` e `docs/architecture/skills-contexto-ferramentas.md`. A instalação usa a distribuição gerada `dist/ilia`; mantenha somente a fonte organizada.

Segurança e experiência de conexão: regras transversais em `SECURITY.md`, autenticação assistida em `docs/security/authentication.md` e helpers locais em `scripts/security/`. Não envie senhas, secret values ou tokens pelo chat. O diálogo mascarado é local e não anonimiza um segredo já enviado.

Documentação geral vigente: `DOCUMENTACAO.md` na raiz. Antes de instalar alterações, revisar o gerador `scripts/update_documentation.py`, executar --write e validar --check.

Versão 0.5.0: 40 habilidades (24 oficiais, 1 método Superpowers/MIT, 9 procedimentos gerais, 5 TKE, 1 coordenação), seis papéis aprimorados, guia SDD/perguntas e fechamento em PR/Wiki Azure DevOps. Consulte DOCUMENTACAO.md na raiz para o estado atual.

## Atualizacao 0.5.2 — PySpark batch

41 habilidades: adicionada `databricks-pyspark-batch` em `skills/generalistas/`, categoria `generalista_curada`. Curadoria propria do ILIA baseada em documentacao e repositorios oficiais Apache Spark, Python, Databricks e Delta Lake; nao e skill oficial upstream. Cobre custo de leitura/shuffle, gravacao seletiva, retencao e testes. Fontes e limites ficam na skill. Nenhum runtime ou recurso cloud instalado. As contagens anteriores descrevem versoes historicas.

## Atualização (não publicada) — curadorias ADF e Synapse serverless

45 habilidades: adicionadas `adf-authoring` e `synapse-serverless-sql` em `skills/generalistas/`, categoria `generalista_curada`, pelo processo de `capabilities/admission.md` (curadoria local, sem cópia, instalação ou execução de upstream). Síntese própria do ILIA a partir da documentação oficial Microsoft Learn de Data Factory e Synapse serverless SQL, verificada em 13/11/2026; não são skills oficiais upstream. `adf-authoring` cobre o JSON de pipeline, dataset, linked service, trigger, Copy activity e Databricks Notebook activity com parâmetros, retry/timeout e falha propagada. `synapse-serverless-sql` cobre views sobre Delta/Parquet com OPENROWSET, external tables Parquet, credenciais, tipos e custo. Os índices oficiais `azure-data-factory` e `azure-synapse-analytics` ficam para a plataforma (IR/SHIR, rede, CI/CD, limites; workspace, pools dedicados). Fontes e pontos não confirmados ficam em `references/sources.md` de cada skill. Nenhum recurso cloud foi acessado.

## Atualização 0.5.4 — contratos dos seis perfis

Os perfis receberam descrições de acionamento e instruções específicas de entradas, método, autonomia, interfaces, entregas e conclusão. Validação de qualidade e revisão técnica têm escopos distintos. A coordenação usa os papéis conforme a necessidade, sem iniciar seis agentes por padrão. Veja [perfis e passagem de trabalho](architecture/perfis-agentes.md).

O build inclui `.codex/agents/`, mas distribuir arquivos de projeto não garante que o host descubra esses papéis ao mencionar o plugin fora da pasta ILIA. O uso deve confirmar o suporte da sessão e fornecer as instruções do perfil à execução acionada; refresh não comprova ativação nem execução dos seis papéis.

## Atualização 0.5.5 — Claude Code

O mesmo pacote funciona no Claude Code, seguindo o modelo multiplataforma do Synthesis: uma fonte de instruções e vários manifestos finos. `.claude-plugin/plugin.json` e `.claude-plugin/marketplace.json` (marketplace `ilia-local`, aponta para `dist/ilia`) ficam ao lado de `.codex-plugin/`; `CLAUDE.md` importa `AGENTS.md`; as notas de tradução de ferramentas ficam em `skills/coordenacao/ilia/references/`. O build gera `agents/*.md` (subagentes Claude) a partir de `.codex/agents/*.toml`, que continua sendo a fonte única dos seis papéis. Não há MCP. Os hooks de roteamento de habilidades estão descritos em [ILIA no Claude Code](claude-code.md).

Instalar a partir da pasta ILIA:

```powershell
python scripts/install_ilia.py --host claude   # só Claude Code
python scripts/install_ilia.py --host all      # Codex e Claude Code
python scripts/install_ilia.py --host all --extras   # também o plugin opcional ilia-azure-extras
```

O plugin opcional `ilia-azure-extras` traz as habilidades oficiais Files, Functions, Logic Apps, Key Vault, Pipelines, RBAC, Private Link e VNet (lista em `capabilities/optional-plugins.json`). Fora do plugin principal, elas deixam de ocupar o catálogo de habilidades de toda conversa. Não é preciso lembrar disso: quando um pedido fala de um desses recursos e o opcional não está instalado, o agente pergunta se você quer instalar e só roda o comando com a sua confirmação. Depois de instalado, ele é atualizado em todo `--refresh`.

Equivale a `claude plugin marketplace add <pasta ILIA>` seguido de `claude plugin install ilia@ilia-local`. Após mudanças, use `--refresh` e abra uma nova conversa. No Claude Code as skills aparecem como `/ilia:ilia`, `/ilia:ilia-refinar-rd020` etc.

## Atualização automática

Uma tarefa agendada opcional mantém a instalação em dia sempre que os arquivos-fonte mudam: `scripts/install_auto_refresh.ps1` a registra e `scripts/auto_refresh.py` faz o trabalho (regenera a documentação e executa `install_ilia.py --refresh`). Funciona para Claude Code e Codex. O passo a passo, o que ela não faz e a solução de problemas estão em [ILIA no Claude Code](claude-code.md).

## Atualização 0.5.6 — economia de tokens no Claude Code

Compactação orientada, modelo por papel e medição do custo fixo de contexto. Veja [Economia de tokens](claude-code.md#economia-de-tokens).
