# Admissão das habilidades oficiais — 06/11/2026

Autorização: usuário solicitou instalar as habilidades generalistas oficiais dos serviços utilizados na arquitetura, separadas dos contextos TKE.

Foram inspecionados metadados, procedimentos de entrada, dependências locais, licenças e caminhos de instalação.
Os snapshots foram resolvidos por commit imutável antes da cópia. O instalador oficial bundled skill-installer foi usado por suas rotinas de validação e cópia; nenhum instalador dos fornecedores foi executado.
Foram instaladas somente as pastas de habilidades selecionadas e seus documentos necessários, sem registrar hooks, MCPs ou agentes externos.

Fontes:
- https://github.com/MicrosoftDocs/Agent-Skills
- https://github.com/microsoft/azure-skills
- https://github.com/databricks/databricks-agent-skills
- https://github.com/microsoft/skills-for-fabric

Licenças mantidas por habilidade em upstream-attribution: MicrosoftDocs CC-BY-4.0 e MIT para código; Azure skills  MIT; Databricks License para uso em conexão com serviços Databricks. Não foi atribuída licença MIT ao conteúdo Databricks.

Evidência: installation-verification.json, catalog.json e upstream.lock.json.
O status installed_locally_verified comprova arquivos e referências locais. Não representa homologação cloud nem confirmação de descoberta pelo host nesta conversa.
Os registros anteriores foram preservados em capabilities/history.
