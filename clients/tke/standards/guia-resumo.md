# Resumo normativo TKE

Fonte: Guia de Padrões e Convenções TKE v1.0, disponível no canal interno do cliente. Este resumo orienta o carregamento; a seção original é a autoridade.

- Seção 1: RD020 em inglês antes do desenvolvimento, com critérios e cenários; não criar especificação concorrente.
- Seção 2: ADF orquestra; SHIR conecta fontes privadas; Logic Apps e Function App entram conforme a dependência.
- Seção 3: novos nomes em português e snake_case; preservar legado; branches e PRs vinculados a Jira/REQ.
- Seção 4: landing preservada e imutável, staging com limpeza/tipos/deduplicação, curated com regras de negócio; QA e Prod em contas distintas com mesmo path relativo. Synapse lê curated; consumo a jusante lê Synapse.
- Seção 5: notebooks chamados pelo ADF. UC e opções de disponibilização precisam das validações indicadas no guia; não criar Jobs/Lakeflow como consequência automática.
- Seção 6: exceções e contratos quebrados propagam falha; qualidade comum a desenvolver e validar; quarentena posterior.
- Seção 7: run_id relaciona ADF, notebooks e evidências; run_log não deve ser declarado existente sem evidência. Nunca registrar dados pessoais completos ou credenciais.
- Seção 8: separar prontidão, QA, negócio, CAB, publicação manual e verificação. Não declarar entrega pronta só porque o código está desenvolvido.

Retenção física não definida não implica exclusão. Os testes e decisões em validação do guia são requisitos futuros, não fatos implantados.
