---
name: ilia-evoluir-contexto
description: "Atualize o conhecimento e as habilidades de procedimento do cliente do ILIA com decisões, padrões e aprendizados sobre a arquitetura TKE. Use quando o usuário trouxer uma regra nova, corrigir o contexto ou pedir para manter o projeto atualizado; não para reescrever skills oficiais Microsoft/Databricks."
---

Segurança: nunca pedir, reproduzir ou gravar segredos ou tokens (chat, arquivos, handoffs); se expostos, orientar rotação sem repetir o valor nem prometer apagar histórico. Antes de autenticação/operação cloud, [política de segurança](../../../../SECURITY.md), preflight e assistência de login; demanda local/documental não exige login.

# Evoluir o contexto do cliente

## Localizar a fonte e carregar o contexto

Leia a [localização do projeto](../../../../.ilia/project.json) (contrato do pacote, não configuração nativa do Codex): `source_workspace` é a pasta fonte do ILIA. Na pasta ILIA, use a fonte local; vindo de um cache instalado, use `source_workspace` como fonte viva para README, instruções, contexto e edições, sem manter conhecimento novo só no cache. Fonte inacessível: informe a limitação e peça a localização antes de editar; não grave numa cópia como se fosse a oficial.

Demanda TKE: leia uma vez `AGENTS.md`, `clients/tke/context-index.json` e `clients/tke/standards/guia-resumo.md`; depois só fontes/seções pertinentes à decisão atual, reutilizando o já carregado sem mudança. README e START-HERE são para onboarding, apresentação ou manutenção, não leitura repetida por componente/subagente. Pedido generalista sem vínculo TKE não carrega contexto do cliente. O Guia de Padrões e Convenções TKE define a arquitetura alvo, com os itens em validação identificados; considere as instruções específicas da solicitação ao aplicar o contexto.

## Manter conhecimento e procedimentos

Edite sempre a fonte viva, não o cache do plugin. Antes de mudar, leia o documento/habilidade e os seus usos; escolha o menor ajuste que preserve a intenção do usuário. Não transforme uma exceção específica em regra geral.

- Fato, conceito, fórmula ou dono do negócio: `clients/tke/business` e RD020 quando específico da demanda.
- Arquitetura, padrão ou configuração do cliente: `clients/tke/architecture`, `standards` ou `environment` conforme a natureza.
- Decisão/exceção que muda a aplicação do guia: `clients/tke/decisions`.
- Procedimento repetido que muda as decisões do agente: skill de procedimento em `skills/procedimentos/tke/ilia-*`.
- Interface/API ou capacidade geral do fornecedor: documentação oficial e catálogo; mantenha as skills oficiais separadas.

Registre origem (declaração do usuário, guia/seção ou evidência técnica), data, escopo, estado declarado/validado/proposto e substituição de entendimento anterior. Se houver conflito com o guia, explicite-o e aplique a decisão atual do usuário dentro do escopo autorizado; não invente aceite corporativo. Preserve os originais em `sources` e o manifesto de seus hashes.

Atualize o índice de contexto e o registro de mudanças quando pertinente. Não grave segredos, tokens ou linhas pessoais. Não altere configurações de outra conta ou projeto para resolver um problema contextual.

Mudança em documentos de cliente é lida da fonte viva na próxima consulta; não depende de copiar o cache. Mudança nas skills/manifests requer validar o pacote, atualizar a versão e reinstalar a cópia local com o procedimento em `docs/plugin-ilia.md`. Use o script do projeto para essa atualização; ele só gerencia o pacote ILIA. Mudanças reais em nuvem seguem seu próprio escopo.

Relate o que mudou, por quê, a fonte, o estado de validação e limitações. Registre apenas aprendizados sustentados, sem depender do histórico deste chat.

Para apresentação/visão geral do pacote, consultar `DOCUMENTACAO.md` na raiz da fonte viva. Mudanças estruturais, habilidades, políticas ou scripts exigem atualizar a documentação central pelo procedimento do AGENTS.md antes de concluir a entrega.

## Aprender com execuções e correções

Registre somente o aprendizado que muda uma decisão futura: problema/escopo, fonte (usuário, guia ou execução/commit/run_id), conclusão, evidência, estado (hipótese, declarado ou validado), limite e entendimento substituído. Uma pipeline CI vermelha não comprova a causa; um teste verde com fixture não comprova a integração real. Não chamar uma proposta de “aprovada” sem decisão correspondente.

Antes de registrar, procurar conhecimento existente e conciliar duplicações/conflitos. Fato/decisão TKE fica no contexto do cliente; resultado da demanda na entrega; melhoria reutilizável no procedimento próprio. Nunca alterar a capacidade oficial para incorporar regra do cliente. Após corrigir o conhecimento, apontar os documentos e procedimentos afetados, atualizar os índices e a documentação central e explicar a mudança. Isso é memória documental curada, não treinamento automático do modelo.
