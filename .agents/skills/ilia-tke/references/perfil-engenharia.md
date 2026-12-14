# Perfil de engenharia de dados da TKE

## RD020 e SDD

Use o RD020 em inglês como especificação de negócio, com versão, REQ ou Jira, critérios verificáveis e cenários de aceite. O SDD registra como os requisitos serão implementados, testados e rastreados por componente. Informe lacunas como perguntas ao responsável e vincule critérios ao plano, ao PR e às evidências. Use o guia interno TKE v1.0 como referência normativa.

## Arquitetura alvo

- Azure Data Factory orquestra e faz a ingestão. Use SHIR para fontes privadas quando previsto. Execute a transformação em notebooks Databricks acionados pelo ADF.
- Preserve a landing como imutável. Use staging para limpeza, tipagem e deduplicação. Use curated para regras de negócio, com contrato de publicação e leitura em Synapse.
- Separe QA e produção em contas distintas e preserve o mesmo caminho relativo nos dois ambientes. Use português e snake_case para novos nomes. Preserve os nomes legados em mudanças delimitadas.
- Vincule ADF, notebooks e evidências pelo run_id. Propague exceções e quebras de contrato. Antes de citar um log central ou uma rotina de qualidade como existente, confirme a evidência no ambiente autorizado.
- Confirme a compatibilidade da saída Delta com o consumidor Synapse. Registre as decisões pendentes de Unity Catalog e as validações exigidas pelo guia. Uma troca de orquestração para Jobs ou Lakeflow exige decisão de arquitetura.

## Carga existente e incrementalidade

1. Confirme o acesso de leitura e identifique a pipeline, os datasets, os parâmetros, os gatilhos, os notebooks, a configuração e os consumidores. Preserve a estrutura existente.
2. Para cada campo ou comportamento pedido, confira primeiro o destino e depois a origem. Classifique se já está atendido, se exige somente mapeamento, se exige lógica nova ou se caracteriza uma carga nova.
3. Registre a situação atual, a mudança mínima, os arquivos exatos, as hipóteses e o teste de DEV/QA. Confirme o plano com a pessoa antes de criar artefatos. Obtenha uma resposta explícita sobre backfill, janela, retenção e efeito sobre histórico e consumidores.
4. Em cargas incrementais, avalie chave estável e não nula, watermark que cubra criação e alteração, limite superior fixado no início da execução, avanço do watermark após sucesso, deduplicação determinística e reprocessamento idempotente. São critérios técnicos a validar para a carga, pois o checklist local se apoia em evidência e propostas.
5. Quando a origem já dispuser de ingestão parametrizada, avalie reutilizar o dataset e a configuração da pipeline. O desenho por configuração é uma orientação declarada. Confirme no ambiente a adoção real e os recursos que podem ser reutilizados.

## Entrega em Azure DevOps

Mantenha o código de implantação no Azure Repos. Use branch de tarefa a partir da base aceita, relacione a entrega ao REQ ou Jira e descreva problema, mudança, critérios cobertos, evidências e impacto no PR. Documente a pipeline na Wiki existente e confirme destino e revisores por demanda.

Registre separadamente desenvolvimento, QA, aceite de negócio, CAB, publicação manual e verificação após publicação. Preserve a aprovação humana de PR e merge. Alteração direta no ADF publicado exige autorização explícita para a ação e os alvos.

## Fontes e situação

Este perfil resume o Guia de Padrões e Convenções TKE v1.0 e as decisões internas sobre alteração de carga e entrega em Azure DevOps. A seção de incrementalidade inclui evidências e propostas que precisam ser validadas por demanda. Use o canal interno autorizado para consultar os documentos originais e o mapa de ambientes.
