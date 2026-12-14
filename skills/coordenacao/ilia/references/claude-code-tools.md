# ILIA no Claude Code

As instruções do ILIA são independentes de plataforma. Esta nota só traduz termos usados nos documentos do pacote para o Claude Code.

| No pacote | No Claude Code |
|---|---|
| `@ILIA` / `$ilia` | `/ilia:ilia` (ou descreva a demanda; a skill é acionada pela descrição) |
| `$ilia-refinar-rd020` etc. | `/ilia:ilia-refinar-rd020` etc. |
| Instruções do projeto (`AGENTS.md`) | `CLAUDE.md` da pasta ILIA importa `AGENTS.md`; em cópia instalada, a skill `ilia` é o ponto de entrada |
| Papéis em `.codex/agents/*.toml` | Subagentes em `agents/*.md` do plugin (gerados pelo build a partir dos `.toml`), chamados pela ferramenta `Agent` com o nome do papel, por exemplo `ilia:analista-demanda` |
| Lista de tarefas | `TaskCreate` / `TaskUpdate` |
| Carregar uma skill | Ferramenta `Skill` |

## Regras que não mudam

- Segurança, autenticação assistida e política de segredos: `SECURITY.md`.
- Fonte viva: `.ilia/project.json` (`source_workspace`). Não edite a cópia instalada no cache do Claude Code.
- Habilidade instalada não prova login, permissão nem execução. Subagentes só são acionados quando houver ganho real, e recebem explicitamente cliente, guia, RD020, limites e artefatos.
- O plugin não adiciona MCP. Ele traz quatro hooks (`hooks/hooks.json`; a pasta-fonte repete os mesmos em `.claude/settings.json` e o do plugin cede a vez ali):
  - `skill_router.py` (UserPromptSubmit): compara o pedido com `capabilities/skill-routing.json` e injeta uma linha com as habilidades do assunto ainda não carregadas. Só aconselha.
  - `require_skills.py` (antes de Write/Edit): bloqueia notebook, `.py` com PySpark, JSON do ADF, SQL  sem a habilidade do recurso.
  - `guard_git.py` (antes de Bash/PowerShell): bloqueia switch, checkout de branch, merge, rebase, stash, reset --hard e worktree add/remove sem `ilia-isolar-git`. Leitura e commit passam.
  - `guard_data_access.py` (antes de Read/Grep/Bash/PowerShell e da consulta DAX do MCP do consumo a jusante): bloqueia ler o conteúdo de arquivos de dados (CSV, Parquet, Excel, `_delta_log`), clientes SQL e APIs de consulta diretos, bibliotecas de leitura de dados, downloads do lake e DAX, e abre a confirmação do Claude Code: aprovar só quando a pessoa autorizou essa leitura na conversa (motivo, o que será lido, ambiente e limite). Cabeçalho (`Read` com `limit: 1`, `head -n 1`), contagem de linhas e `scripts/security/schema_probe.py` passam. Ver `SECURITY.md`.
  Todos leem só o transcript local, não acessam rede e liberam em caso de erro interno.
- O catálogo de habilidades do Claude Code tem limite de tamanho. Com as descrições longas das habilidades oficiais, parte das habilidades do ILIA pode chegar ao modelo só com o nome; por isso o roteador cita os nomes completos (`ilia:<nome>`), que a ferramenta `Skill` aceita mesmo sem descrição.
