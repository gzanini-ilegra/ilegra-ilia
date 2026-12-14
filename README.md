# ILIA Engenharia de Dados

Pacote de assistência à engenharia de dados Azure, Databricks , com capacidades técnicas oficiais e contexto TKE separado.

**Comece pela [documentação geral do pacote](DOCUMENTACAO.md)**: apresentação, arquitetura, organização das pastas, catálogo de habilidades, papéis, segurança, autenticação e manutenção.

- [Início rápido](START-HERE.md)
- [Instruções do projeto](AGENTS.md)
- [Segurança e credenciais](SECURITY.md)
- [Instalação e atualização](docs/plugin-ilia.md)
- [ILIA no Claude Code](docs/claude-code.md)
- [Índice de habilidades](skills/index.json)
- [Contexto TKE](clients/tke/README.md)

Invoque **@ILIA** e descreva a demanda. A fonte é organizada em skills generalistas, procedimentos TKE e coordenação; a distribuição é gerada pelo instalador. Perguntas documentais não exigem autenticação cloud.

Ao alterar a estrutura ou o comportamento do pacote, revise a documentação central e execute `python scripts/update_documentation.py --write`. A validação impede instalar uma fonte cuja documentação esteja desatualizada.

Biblioteca de métodos para consulta: [Superpowers — habilidades e casos de uso](docs/references/superpowers.md), com situação de instalação identificada.

## Começar no Codex

Clone o repositório privado da equipe e abra a pasta clonada como projeto no Codex. Para instalar o plugin no Codex local, use Python 3.11 ou superior e deixe a CLI do Codex disponível no PATH. Na raiz do clone, execute:

```powershell
python scripts/validate_plugin.py
python scripts/install_ilia.py --host codex
```

Depois, abra uma nova conversa no projeto e invoque `@ILIA` ou `$ilia`. Use sua própria sessão e suas permissões para trabalhar com os ambientes TKE.

Abra o clone no Codex e use $ilia-tke para aplicar os padrões do cliente. O projeto também oferece [modelos de RD020](docs/modelo-rd020.md) e [SDD](docs/modelo-sdd.md) em Markdown.
