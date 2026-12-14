---
name: ilia-engenharia-tke
description: "Planeje, implemente ou revise cargas e alterações TKE no ILIA usando ADF, ADLS Gen2, notebooks Databricks, qualidade e Synapse. Use quando houver escopo técnico e critérios de uma demanda, sem presumir autorização de execução em nuvem."
---

Segurança: nunca pedir, reproduzir ou gravar segredos ou tokens (chat, arquivos, handoffs); se expostos, orientar rotação sem repetir o valor nem prometer apagar histórico. Antes de autenticação/operação cloud, [política de segurança](../../../../SECURITY.md), preflight e assistência de login; demanda local/documental não exige login.

# Engenharia de dados TKE

## Localizar a fonte e carregar o contexto

Leia a [localização do projeto](../../../../.ilia/project.json) (contrato do pacote, não configuração nativa do Codex): `source_workspace` é a pasta fonte do ILIA. Na pasta ILIA, use a fonte local; vindo de um cache instalado, use `source_workspace` como fonte viva para README, instruções, contexto e edições, sem manter conhecimento novo só no cache. Fonte inacessível: informe a limitação e peça a localização antes de editar; não grave numa cópia como se fosse a oficial.

Demanda TKE: leia uma vez `AGENTS.md`, `clients/tke/context-index.json` e `clients/tke/standards/guia-resumo.md`; depois só fontes/seções pertinentes à decisão atual, reutilizando o já carregado sem mudança. README e START-HERE são para onboarding, apresentação ou manutenção, não leitura repetida por componente/subagente. Pedido generalista sem vínculo TKE não carrega contexto do cliente. O Guia de Padrões e Convenções TKE define a arquitetura alvo, com os itens em validação identificados; considere as instruções específicas da solicitação ao aplicar o contexto.

## Antes de escrever qualquer artefato

Carregue com a ferramenta de skills, antes da primeira linha de código ou JSON:

- notebook, PySpark, Delta, MERGE: `databricks-pyspark-batch` (streaming: `databricks-spark-structured-streaming`);
- cluster/compute, runtime, job, secret scope ou erro da plataforma Databricks: `azure-databricks`;
- JSON de pipeline, dataset, linked service, trigger: `adf-authoring` (IR/SHIR, rede, CI/CD ou limites do ADF: `azure-data-factory`);
- pastas e permissões no lake: `azure-storage`;
- tabela registrada, schema, grants: `databricks-unity-catalog`;
- view, external table ou CETAS no Synapse serverless: `synapse-serverless-sql` (workspace, rede ou pools: `azure-synapse-analytics`).

Depois leia [padrões de carga incremental](../../../../clients/tke/architecture/padroes-carga-incremental.md) e confira o checklist dele. Vale para POC, simulação e teste de tempo. Registre na entrega quais habilidades foram carregadas.

## Papel do ADF e do Databricks

Siga [ADF só traz o dado para o lake](../../../../clients/tke/decisions/adf-somente-ingestao.md). O Copy do ADF grava a fonte em `01-landing` no formato entregue (arquivo no original; extração de banco em Parquet) e depois dispara os notebooks. O notebook de staging lê a landing com schema explícito, limpa, tipa e deduplica. O notebook de curated aplica qualidade e negócio. Não proponha nem implemente Copy que grave em staging ou curated, conversão de formato de arquivo já na landing ou mapeamento de tipos no ADF como substituto do notebook.

Ao propor o desenho, diga ao desenvolvedor que esse é o padrão e explique o motivo em poucas linhas, usando a seção "Por que trabalhar assim" da decisão. Se ele pedir outro caminho ou o código trouxer um, não bloqueie a conversa: peça a justificativa com as quatro respostas da decisão (o que muda, por que o padrão não atende e com qual evidência, como ficam tipagem/deduplicação/linha inválida, quem aprovou). Escreva essa justificativa no RD020, no PR e na seção "Desvio do padrão" do Wiki. Sem justificativa, aponte o desvio como achado da revisão e não declare a entrega pronta. Carga legada não é reescrita só por isso; numa alteração, avalie a troca e registre a escolha no PR.

## Contrato da entrega de notebook

No fluxo ADF/Databricks, o notebook entregue para implementacao e um programa executavel, chamado pela Notebook activity com os parametros definidos entre os componentes. Ler config/parametros, processar landing, aplicar staging/curated, regra de carga e retencao e persistir conforme o escopo. ADF continua sendo o orquestrador; nao substituir esse fluxo por um planejador ou instrucoes para outra IA.

Proibicao de executar/escrever no ambiente oficial nao proibe preparar codigo com chamadas reais de leitura/escrita para revisao em branch. Separar implementacao, validacao local, execucao QA e publicacao. Registrar o que foi efetivamente feito. Material demonstrativo nao e entrega operacional. Nao transformar anos, IDs e retencoes ilustrativas em constantes do produto. Comentarios devem explicar codigo e decisoes; explicacoes ao agente ficam fora do notebook.

## Nova demanda ou alteração

Antes de desenhar, faça a triagem. Se já existe pipeline, notebook, config ou tabela para o conjunto (coluna nova, regra nova, mudança de frequência, retenção ou estratégia, correção de lógica), é **alteração**: carregue `ilia-alterar-carga-tke` e conclua a descoberta (preflight de acesso, leitura do que existe, conferência da origem, hipóteses, impacto e decisão de backfill) antes de qualquer código. Não trate uma alteração como carga nova. Na dúvida, procure no inventário do ADF a pipeline, o dataset ou o arquivo antes de criar algo. Ver [alteração de carga](../../../../clients/tke/decisions/alteracao-de-carga.md).

## Ao receber um SDD

No SDD, registre a fonte de cada informação (RD020, ticket, padrão ou confirmação da pessoa) e marque o que faltar como [PENDENTE]. Siga as instruções e os limites do SDD, carregue as habilidades listadas, não invente o que estiver [PENDENTE] (pergunte ou registre hipótese) e devolva critério → alteração → evidência. O SDD não substitui o RD020.

## Conduzir a alteração

Identifique requisito, versão RD020, plano, repositório/commit e artefatos envolvidos. Para lacunas de requisito, use a habilidade de refinamento; para decisões entre serviços, use arquitetura TKE. Não introduza outra aprovação genérica se o escopo já foi autorizado.

Implemente código no repositório de produto adequado. Prefira templates e capacidades aprovados; novos nomes seguem o guia, sem renomear legado por conveniência. Se delegar, transmita contexto, arquivos sob responsabilidade, saída e limites; evite escritores concorrentes no mesmo arquivo.

Planeje staging e curated com run_id/lote, esquema, chave, updates/deletes, histórico e destino explícitos. O módulo comum de qualidade é uma evolução prevista, não um componente que se presume existente. Verifique schema, contagens reconciliadas, chaves nulas, duplicatas e domínio conforme contrato. Quebra de contrato falha e interrompe promoção; não capture exceção para produzir sucesso no ADF. Quarentena posterior não vira requisito implícito.

Escreva testes úteis para o comportamento alterado, inclusive reexecução do mesmo lote, falha de contrato e consumidor afetado. Diferencie testes locais de QA e execução cloud. Confirme ambiente, identidade runtime e escopo antes de operações; não use partida de cluster, warehouse, carga ou SQL faturável como teste de conexão.

Guarde evidências por critério: commit, ambiente, run_id, contagens agregadas, resultado e limites, sem dados pessoais completos ou tokens. PR/revisão não substituem CAB e publicação manual. Atualize contexto, decisão e handoff quando o trabalho trouxer aprendizado validado, sem alterar a skill oficial do fornecedor.

Todo desenvolvimento no ADF abre branch a partir do `main` do repositório do DataFactory-tk, criado só por `scripts/devops/adf_branch.py` (ver [branch a partir da main](../../../../clients/tke/decisions/branch-adf-a-partir-da-main.md)).

Para a entrega TKE, consultar `clients/tke/decisions/fluxo-entrega-devops.md`: preparar documentação de pipeline no Wiki e PR claro para decisão humana. Usar os procedimentos gerais de SDD, diagnóstico, validação e PR/Wiki conforme a fase; não presumir autorização de merge ou publicação.
