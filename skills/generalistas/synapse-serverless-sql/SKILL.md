---
name: synapse-serverless-sql
description: "Escreva e revise o consumo em Synapse serverless SQL: views sobre Delta com OPENROWSET, external tables sobre Parquet, credenciais, tipos e custo por dado processado. Use ao criar ou alterar views, external tables ou CETAS; workspace, rede, pools dedicados e CI/CD ficam em azure-synapse-analytics."
---

# Consumo em Synapse serverless SQL

Habilidade generalista curada pelo ILIA a partir da documentação oficial Microsoft Learn. Não é uma skill publicada pela Microsoft. Não contém regras de cliente; camadas, schemas, nomes, identidades e consumidores vêm da demanda e do contexto do cliente. Referências verificadas em 13/11/2026; nenhum repositório upstream foi instalado ou executado.

Plataforma (workspace, rede, private endpoints, RBAC do workspace, pools dedicados, Spark pools, Synapse Link, CI/CD, auditoria) fica no índice oficial `azure-synapse-analytics`: carregue-o só quando o assunto for esse.

## Escolher a referência

- View sobre Delta ou Parquet, partições e o que não fazer com a pasta Delta: [Delta e Parquet](references/delta-parquet.md).
- Data source, credencial, file format, external table e CETAS: [Objetos e acesso](references/objects-access.md).
- Tipos, collation, schema inferido, tamanho de arquivo e custo: [Tipos e custo](references/types-cost.md).
- Origem e limites: [Fontes oficiais](references/sources.md).

## Decidir o objeto

| Dado no lake | Objeto de consumo |
|---|---|
| Tabela Delta | View com `OPENROWSET(... FORMAT = 'DELTA')` na pasta raiz da tabela; external table sobre pasta Delta não é suportada no serverless |
| Parquet comum (não Delta), sem partição | External table ou view com `OPENROWSET` |
| Parquet particionado em pastas `col=valor` | View com curingas e `filepath()`; external table ignora as colunas de partição |
| Resultado materializado de uma consulta | CETAS (grava arquivos novos; não atualiza sozinho) |

## Escrever o objeto

1. Partir do contrato: tabela de origem e formato real, colunas e tipos expostos, granularidade, filtros obrigatórios, identidade de quem consulta e consumidor (relatório, outra consulta).
2. Declarar o schema com `WITH (...)`: tipos mínimos e collation UTF-8 nas strings. Schema inferido serve para explorar, não para publicar.
3. Expor só as colunas do contrato, com nomes estáveis. Renomear ou mudar o tipo de uma coluna publicada é mudança de contrato para o consumidor.
4. Definir o acesso ao storage por identidade (usuário do Entra ou identidade gerenciada) e conferir que ela tem permissão no caminho. Nunca escreva o segredo de SAS no script versionado.
5. Usar `CREATE OR ALTER VIEW` em script reexecutável. Validar sintaxe e schema com `sp_describe_first_result_set`, sem ler linhas quando a política do pacote restringir dados.

## Artefato e permissão de execução

Escrever ou revisar o DDL não autoriza executá-lo num banco compartilhado. Consultas serverless são cobradas por dado processado e CETAS grava no lake: as duas seguem a autorização da tarefa. Quando o pedido é o objeto operacional, entregue o DDL real, não um esboço. Valores de exemplo (caminhos, datas, nomes) não viram requisito.
