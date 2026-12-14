# ILIA no Codex

As instruções do ILIA são independentes de plataforma. Esta nota traduz termos do pacote para o Codex.

| No pacote | No Codex |
|---|---|
| `@ILIA` / `$ilia` | Menção `@ILIA` no seletor ou `$ilia` |
| Instruções do projeto | `AGENTS.md` na pasta ILIA |
| Papéis | `.codex/agents/*.toml` (fonte única dos seis papéis; o Claude Code recebe cópias geradas em `agents/*.md`) |
| Instalação | `python scripts/install_ilia.py` (`--host codex`; `--extras` para o plugin opcional `ilia-azure-extras`) |
| Carregar uma habilidade | `$nome` ou ler o `SKILL.md` da habilidade antes de agir |
| Hooks | `.codex/hooks.json` na pasta-fonte: roteador de habilidades (UserPromptSubmit) e travas antes de `apply_patch` e de comandos de branch. Rodam só depois de revisados e marcados como confiáveis (`/hooks` ou Configurações > Hooks) |

Sessões abertas antes de um refresh podem manter instruções antigas; valide em uma nova conversa.
