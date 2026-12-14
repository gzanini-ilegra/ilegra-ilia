---
name: ilia-refinar-rd020
description: "Refine RD020 de demandas TKE no projeto ILIA: nova carga, alteração de carga, novo relatório, alteração de relatório ou carga mais relatório. Identifique lacunas, critérios e perguntas sem inventar requisitos."
---

Segurança: nunca pedir, reproduzir ou gravar segredos ou tokens (chat, arquivos, handoffs); se expostos, orientar rotação sem repetir o valor nem prometer apagar histórico. Antes de autenticação/operação cloud, [política de segurança](../../../../SECURITY.md), preflight e assistência de login; demanda local/documental não exige login.

# Refinar RD020 TKE

## Localizar a fonte e carregar o contexto

Leia a [localização do projeto](../../../../.ilia/project.json) (contrato do pacote, não configuração nativa do Codex): `source_workspace` é a pasta fonte do ILIA. Na pasta ILIA, use a fonte local; vindo de um cache instalado, use `source_workspace` como fonte viva para README, instruções, contexto e edições, sem manter conhecimento novo só no cache. Fonte inacessível: informe a limitação e peça a localização antes de editar; não grave numa cópia como se fosse a oficial.

Demanda TKE: leia uma vez `AGENTS.md`, `clients/tke/context-index.json` e `clients/tke/standards/guia-resumo.md`; depois só fontes/seções pertinentes à decisão atual, reutilizando o já carregado sem mudança. README e START-HERE são para onboarding, apresentação ou manutenção, não leitura repetida por componente/subagente. Pedido generalista sem vínculo TKE não carrega contexto do cliente. O Guia de Padrões e Convenções TKE define a arquitetura alvo, com os itens em validação identificados; considere as instruções específicas da solicitação ao aplicar o contexto.

## Refinamento

Consulte o roteiro e o modelo aplicável em `clients/tke/sources`. RD020 é a especificação da demanda; não crie outra especificação de negócio concorrente. Exemplos preenchidos não são requisitos reais.

Identifique REQ/Jira, versão, dono, aprovadores/validadores, problema, benefício ou justificativa qualitativa, escopo, impacto, acesso/LGPD/ICS e critérios verificáveis. Não fabrique valores financeiros, fórmulas ou aceites.

Para carga: origem/conector, acesso/SHIR, formato, volume, frequência, prazo/timezone, carga inicial/incremental, chaves, watermark, updates/deletes, histórico/backfill, retenção e regras de nulos/duplicatas. O desenho técnico segue [ADF só traz o dado para o lake](../../../../clients/tke/decisions/adf-somente-ingestao.md); se a demanda pedir outro caminho, a justificativa de desvio entra na seção técnica do RD020. Para alteração de carga (modelo 2), o RD020 precisa trazer ou receber como pergunta: pipeline/notebook/tabela atual (nome ou link), como é hoje e como fica depois, evidência do problema ou da necessidade, consumidores afetados (Synapse, outras pipelines), se as informações pedidas existem na origem e com que nome, e a **decisão de backfill**: a mudança vale só para as próximas cargas ou também para o que já foi carregado, por qual período e com que validação. Também retenção, histórico e reprocessamento afetados. A descoberta técnica segue `ilia-alterar-carga-tke` ([decisão](../../../../clients/tke/decisions/alteracao-de-carga.md)); o que ela não responder vira pergunta ao responsável.

Para BI: disponibilidade Synapse, workspace/modelo, indicador/cálculo/visual, granularidade, filtros, RLS, dataflow Gen1/Gen2, refresh, gateway quando necessário e audiência. Indicador sem fórmula não está pronto. Não presuma que toda demanda precisa de carga nova.

Registre respostas como completo, pendente ou não aplicável com justificativa, sempre ligadas ao campo e à fonte. Devolva perguntas objetivas agrupadas por dependência e uma conclusão de prontidão com limites. Faltas de negócio precisam do responsável; descobertas técnicas autorizadas podem prosseguir. O guia prevê pelo menos dois cenários técnicos e dois de negócio; não confunda a análise documental com testes executados.

## Perguntas orientadas por evidências

Depois de ler o RD020 real, reconstrua o resultado pretendido e confronte os campos com os critérios, guia e decisões/evidências pertinentes. Classifique fatos documentados, hipóteses e lacunas. Pergunte primeiro sobre contradições e decisões com maior efeito; não recitar todos os campos já respondidos. Faça rodadas curtas (normalmente até três perguntas), explicando a consequência da resposta. Continue análise independente das lacunas.

Exemplos de investigação, apenas quando o requisito correspondente estiver presente: “Como identificar alterações em registros antigos se o watermark usa criação?”, “Se o mesmo lote chegar duas vezes, qual resultado deve permanecer?”, “O total do relatório deve reconciliar com qual fonte e período?”, “A origem informa exclusões ou será necessária outra regra aprovada?”. Não presumir que esses cenários existem ou que a solução é uma tecnologia específica.

Critique de forma construtiva: requisito/evidência → risco concreto → pergunta ou alternativa testável. Uma regra contraditória permanece pendente para a etapa dependente. Registrar respostas e origem no RD020, com conteúdo final em inglês conforme o guia. Planejamento de sprint não transforma requisito incompleto em compromisso.
