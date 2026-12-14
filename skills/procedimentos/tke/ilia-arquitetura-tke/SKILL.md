---
name: ilia-arquitetura-tke
description: "Planeje arquitetura e contratos de dados da TKE no ILIA aplicando o Guia Padrões e Convenções: ADF, ADLS, notebooks Databricks, qualidade, consumo Synapse . Use para decisões e integrações entre esses serviços."
---

Segurança: nunca pedir, reproduzir ou gravar segredos ou tokens (chat, arquivos, handoffs); se expostos, orientar rotação sem repetir o valor nem prometer apagar histórico. Antes de autenticação/operação cloud, [política de segurança](../../../../SECURITY.md), preflight e assistência de login; demanda local/documental não exige login.

# Arquitetura TKE

## Localizar a fonte e carregar o contexto

Leia a [localização do projeto](../../../../.ilia/project.json) (contrato do pacote, não configuração nativa do Codex): `source_workspace` é a pasta fonte do ILIA. Na pasta ILIA, use a fonte local; vindo de um cache instalado, use `source_workspace` como fonte viva para README, instruções, contexto e edições, sem manter conhecimento novo só no cache. Fonte inacessível: informe a limitação e peça a localização antes de editar; não grave numa cópia como se fosse a oficial.

Demanda TKE: leia uma vez `AGENTS.md`, `clients/tke/context-index.json` e `clients/tke/standards/guia-resumo.md`; depois só fontes/seções pertinentes à decisão atual, reutilizando o já carregado sem mudança. README e START-HERE são para onboarding, apresentação ou manutenção, não leitura repetida por componente/subagente. Pedido generalista sem vínculo TKE não carrega contexto do cliente. O Guia de Padrões e Convenções TKE define a arquitetura alvo, com os itens em validação identificados; considere as instruções específicas da solicitação ao aplicar o contexto.

## Aplicar o padrão do cliente

Leia as seções pertinentes do guia e `clients/tke/architecture/fluxo-alvo.md`. Use o guia como arquitetura alvo; não deduza o padrão dos notebooks atuais. Documentação geral do fornecedor descreve capacidades, não a escolha do cliente.

ADF orquestra e só traz o dado para a landing, no formato da fonte; staging e curated são gravadas por notebooks ([decisão](../../../../clients/tke/decisions/adf-somente-ingestao.md)). Desvio desse papel exige justificativa documentada no RD020, no PR e no Wiki; explique o padrão e o motivo ao desenvolvedor antes de pedi-la. SHIR conecta fontes privadas quando aplicável. Landing preserva a fonte e é imutável; staging limpa, tipa e deduplica; curated aplica qualidade e negócio. Novos desenvolvimentos seguem as camadas na ordem. QA e Prod mantêm paths relativos equivalentes em contas distintas. Contexto de mounts e cluster não autoriza criar, remover ou ligar recursos.

Jobs/Lakeflow não fazem parte do fluxo corrente; avalie somente quando a evolução solicitada os incluir. UC, opções de consumo e outros itens marcados em validação precisam da decisão/prova prevista no guia.

Diferencie formato de armazenamento, registro de catálogo e publicação SQL. Uma pasta Delta não pode ser lida como Parquet avulso para contornar compatibilidade. Defina mecanismo Synapse suportado, URI publicado, DATA_SOURCE, FILE_FORMAT e LOCATION. Se a opção exigir materialização adicional ou conciliação com o guia, registre ADR com alternativas e validação necessária.

Separe histórico de negócio, estratégia de carga e retenção física. Sem regra aprovada, não há exclusão automática. SHIR, Azure Files e gateway consumo a jusante são conceitos diferentes.

Produza plano com contratos, dependências, critérios RD020, alternativas, evidências necessárias e decisões abertas. Use os fornecedores para confirmar interfaces e limitações, sem modificar suas skills para codificar o cliente.
