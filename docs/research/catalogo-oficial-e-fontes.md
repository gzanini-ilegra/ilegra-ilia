# Fontes do novo projeto de agentes de dados

Pesquisa em 05/11/2026. Este registro acompanha o [desenho](../architecture/ilia-arquitetura.md). Repositório identificado não significa skill instalada, testada no Codex ou autorizada a executar operações.

## 1 Fonte normativa do cliente

O usuário determinou nesta conversa que o **Guia de Padrões e Convenções TKE** define o padrão da nova arquitetura. Não usar código atual de notebooks como padrão a reproduzir. A seleção de skills gerais deve priorizar fontes oficiais, não uma biblioteca técnica inventada para esta demanda.

| Fonte interna | Local no pacote anterior | Aplicação no desenho |
|---|---|---|
| RD020 oficial 2026 | [DOCX original](../../clients/tke/sources/Project_Name - TKE RD020 - New Template 2026.docx) | Estrutura da especificação da demanda |
| Fluxo da sprint à publicação | [PDF original](../../clients/tke/sources/Fluxo parte 2 - Da sprint à publicação.pdf) | Marcação de validação, CAB e publicação; guia define DoD alvo |
| Mapa de ambiente | [JSON não secreto](../../clients/tke/environment/environment-map.json) | Somente IDs/contextos históricos para futura revalidação |


### Mapa das seções do guia

| Seção | Regra usada |
|---|---|
| 1 Base e SDD | RD020 antes do código, inglês, rastreabilidade e mudança de escopo |
| 2 Ambiente | Recursos e responsabilidades, SHIR e integrações auxiliares |
| 3 Nomenclatura | Novos nomes; Padrão/Adaptado/Arquitetura; branch/PR |
| 4 Camadas e ADLS | landing → staging → curated, conta QA/Prod, imutabilidade e consumidores |
| 5 Databricks e UC | Notebooks via ADF; UC e consumo externo com critérios de validação |
| 6 Erro e qualidade | Falha propagada, DQ comum, contrato quebrado e reprocessamento |
| 7 Alertas e logs | ADF/SHIR, run_id, proposta run_log e evidência sem dados sensíveis |
| 8 DoD | Prontidão, QA, validação de negócio, CAB, publicação, verificação |

## 2 Catálogo oficial candidato

### MicrosoftDocs Agent Skills

[Repositório oficial](https://github.com/MicrosoftDocs/Agent-Skills), [catálogo](https://github.com/MicrosoftDocs/Agent-Skills/blob/main/docs/CATALOG.md) e [descrição Microsoft Learn](https://learn.microsoft.com/en-us/training/support/agent-skills).

É uma coleção Microsoft de skills que organiza acesso à documentação Learn, com conteúdo carregado por necessidade. O catálogo confirma `azure-data-factory`, `azure-synapse-analytics` e `azure-storage`, além de serviços auxiliares. Isso fornece uma base geral por serviço; não garante um workflow executável completo para TKE.

| Capacidade | Evidência consultada | Estado da pesquisa |
|---|---|---|
| ADF/SHIR | [SKILL.md](https://github.com/MicrosoftDocs/Agent-Skills/blob/main/skills/generalistas/azure-data-factory/SKILL.md) | Conteúdo inicial e dependências de rede/documentação inspecionados |
| Synapse | Catálogo oficial, entrada `azure-synapse-analytics` | Presença confirmada; leitura integral da skill e referências fica para admissão |
| Storage | Catálogo oficial, entrada `azure-storage` | Presença confirmada; comparar com a alternativa abaixo antes de habilitar |

O fetch do conteúdo raw Synapse não retornou nesta pesquisa. Por isso não se afirma validação integral dessa skill.

### Microsoft Azure Skills

[Repositório oficial](https://github.com/microsoft/azure-skills). [Skill azure-storage inspecionada](https://github.com/microsoft/azure-skills/blob/main/.github/plugins/azure-skills/skills/generalistas/azure-storage/SKILL.md).

O projeto combina skills e configuração MCP para cenários Azure. A skill Storage distingue Data Lake, Blob e File Shares e descreve alternativas por CLI. Será fonte complementar candidata para Storage/diagnóstico. Avaliar instalação no host e dependências antes de habilitar; não instalar todo o pacote de deploy/Foundry para conseguir conhecimento de Storage.

[microsoft/skills](https://github.com/microsoft/skills) também foi identificado como fonte oficial de padrões SDK. Seu README indica sobreposição com o plugin Azure; usar como complemento direcionado, não como segunda instalação integral.

### Databricks Agent Skills

[Repositório oficial](https://github.com/databricks/databricks-agent-skills).

Selecionar inicialmente `databricks-core`, `databricks-docs` e, quando necessário, `databricks-python-sdk`. O catálogo tem especialidades adicionais e distribuições por CLI/plugin. Jobs e Lakeflow ficam fora da seleção corrente TKE. Revisar requisitos de CLI, referências compartilhadas, autenticação e instruções específicas de host antes da ativação.

O pacote é uma distribuição de capacidades, não um agente permanente. Não copiar `AGENTS.md` do fornecedor para substituir o nosso nem importar automaticamente hooks e geradores de manutenção.

### Microsoft Skills for Fabric 

[Repositório oficial](https://github.com/microsoft/skills-for-fabric), [visão Microsoft Learn](https://learn.microsoft.com/en-us/fabric/fundamentals/skills-for-fabric-overview) e [pacote consumo a jusante](https://github.com/microsoft/skills-for-fabric/tree/main/plugins/consumo a jusante-authoring).

O pacote `consumo a jusante-authoring` atende modelos e definições de relatórios/PBIP; o conjunto Fabric inclui capacidades Gen2. Referências comuns podem ficar fora da pasta individual. O método de instalação pode registrar MCPs/agentes adicionais; isso deve ser inspecionado no host Codex antes de uso. Não inferir cobertura de Dataflows Gen1, gateways ou apps a partir da cobertura Gen2.

### Lacunas tratadas de forma explícita

consumo a jusante Dataflows Gen1, gateway e apps exigem verificação de cobertura por operação. Quando faltar uma skill oficial adequada, usar documentação e APIs oficiais com um adaptador pequeno e testado. A lacuna não será preenchida com instruções que migrem o ambiente para Fabric ou Gen2.


## 3 Contratos técnicos que precisam de conciliação

### Delta, Parquet e Synapse

O guia prefere uma opção Delta externa em validação e admite materialização a partir de managed tables. A [documentação de consulta Delta](https://learn.microsoft.com/en-us/azure/synapse-analytics/sql/query-delta-lake-format) descreve limites de versão/recursos do leitor serverless. Conferir o snapshot Delta, não apenas os arquivos Parquet que o compõem.

A [documentação de tabelas externas](https://learn.microsoft.com/en-us/azure/synapse-analytics/sql/develop-tables-external-tables) traz restrições para pastas Delta. Por isso o desenho exige ADR e teste de QA antes de escolher o mecanismo de consumo. A opção com tabela externa Parquet usa publicação Parquet independente; não troca só o nome do file format de uma pasta Delta.

Esse ponto não revoga o guia nem escolhe uma migração. Delimita um item que o próprio guia deixa em validação, permitindo seguir seu processo sem adotar uma combinação tecnicamente incompatível.

### SHIR e gateway

[Integration Runtime ADF](https://learn.microsoft.com/en-us/azure/data-factory/concepts-integration-runtime): SHIR fornece conectividade/execução para integração do ADF. Gateway consumo a jusante pertence à conectividade de consumo/refresh do consumo a jusante. Não compartilhar identificadores ou assumir equivalência.

### Refresh consumo a jusante


## 4 Suporte do host Codex

[Skills](https://learn.chatgpt.com/docs/build-skills): skills de projeto usam `.agents/skills`; referências e scripts acompanham o pacote. A pasta de documentos de cliente precisa de roteamento explícito; não é carregada automaticamente pelo nome.

[Subagentes](https://learn.chatgpt.com/docs/agent-configuration/subagents): papéis podem ser configurados em `.codex/agents`; suas instruções não criam permissões próprias. O MVP usará a sessão coordenadora e papéis acionados conforme a demanda.

[Plugins](https://learn.chatgpt.com/docs/plugins): podem distribuir skills e MCPs. Não são requisito para começar com um workspace privado de cliente e dependências selecionadas.

## 5 Proveniência e limites desta pesquisa

- Foram consultadas fontes primárias Microsoft, Databricks e OpenAI; não se adotou catálogo comunitário como substituto de fonte oficial.
- Não foram instaladas skills, hooks, MCPs, CLIs ou frameworks.
- As URLs `main` identificam o local consultado, não a revisão de distribuição. O lock de commit/release e hashes será produzido na admissão das dependências.
- Não houve nova consulta ao ambiente Azure, Databricks . A conta desligada permanece desligada.
- Quantidade de estrelas ou reputação pública não foi usada como prova de completude, compatibilidade ou segurança.
