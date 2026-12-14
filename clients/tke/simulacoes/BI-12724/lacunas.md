# Lacunas da definição: BI-12724

Perguntas que quem pegasse a demanda teria que fazer, porque o ticket não responde. Cada uma tem a hipótese adotada para seguir.

| # | Lacuna | Impacto | Hipótese adotada | Estado |
|---|---|---|---|---|
| 1 | Chave primária "não informada" (dito duas vezes) | Bloqueia o upsert e o critério "alterações não geram duplicidade" | Descobrir pela origem (PK/índice único do Azure SQL); se não houver, propor chave e pedir confirmação | resolvida: PK `PK_pecaproduto_id` = `id` (int) |
| 2 | Servidor, banco e schema: "Data Source: informação no AIT" | Bloqueia a conexão | Procurar um linked service do e-sales anterior a 08/10/2026; senão, perguntar ao requester | resolvida em parte: há linked services existentes, mas schema e tabela ainda precisam ser confirmados (ver abaixo) |
| 3 | "Campos solicitados" sem lista no texto; talvez estejam na imagem anexa | Define a validação de campos | Abrir o anexo; se ele não listar os campos, carregar todas as colunas | hipótese: carregar as 35 colunas (anexo não aberto) |
| 4 | Fala em "conexão direta JDBC" e "Azure SQL" | Escolha do conector | Usar o conector Azure SQL Database do ADF, com a credencial do `svc_dataanalytics_la` no Key Vault | hipótese |
| 5 | Exclusões na origem não são tratadas | Registros apagados continuariam no destino | A origem tem a coluna `deleted` (bit), ou seja, exclusão lógica: ela é carregada como campo. Exclusão física continua sem tratamento e vira pergunta ao negócio | parcial |
| 6 | Registro novo vem com `dataAtualizacao` nula? | Fórmula do watermark | Watermark = maior entre `dataCriacaoObjeto` e `dataAtualizacao` (`coalesce`) | hipótese |
| 7 | Fuso de "01:00" | Agenda | 01:00 em America/Sao_Paulo; o trigger só é documentado, não criado | hipótese |
| 8 | Consumo: o ticket pede Dataflow E-SALES no workspace LA_MFG / QM DAPR, e o guia diz que o consumo a jusante lê o Synapse | Caminho de publicação | Simular até curated + contrato Synapse; dataflow e workspace ficam fora (não mexer em consumo a jusante) | fora do escopo |
| 9 | Quantidade de registros não informada | Particionamento e tempo da carga Full | Medir com `COUNT(*)` na origem antes da Full | resolvida: 650.507 linhas em QA |
| 10 | O ticket não é um RD020 (o guia pede RD020 em inglês antes do desenvolvimento) | Processo | Rascunhar o RD020 a partir do ticket | hipótese |

## Achados do preflight (08/11/2026)

- Azure CLI autenticado no tenant e na subscription esperados. Só metadados foram lidos; nenhum recurso foi alterado.
- O `DataFactory-tk` (RG `Data_Lake`) tem 113 linked services. Para o banco do e-sales há dois do tipo SqlServer, ambos com o usuário de serviço pedido no ticket (`svc_dataanalytics_la`) e credencial guardada no próprio ADF:
  - `SQL_Server_ESALES_QA`: banco `ESALES_QA`, servidor `tkejspv.database.windows.net`.
  - `SQL_Server_ESALES_PROD`: banco `ESALESPROD`, servidor `tkeesales.database.windows.net`.
- O Activity Log, consultado desde 15/08/2026, não mostra nenhuma escrita nesses linked services. Indício de que já existiam antes da entrega original, em 08/10/2026. Então podem ser reutilizados na simulação, só para leitura. **Corrigido na comparação:** o Git mostra os dois criados em 07/10/2026, pela própria entrega original; ver [comparacao.md](comparacao.md).
- Também existem `Cosmos_ESales` e as APIs HTTP do e-sales, que não são a origem desta demanda.
- A simulação usa somente `SQL_Server_ESALES_QA`, sem editá-lo.

## Área ilia no ADF (08/11/2026)

- O repositório Git do ADF (`TKE-LATAM / TKE BULA Data Analytics`) fica no tenant `84d9a216…`. A conta ilegra, convidada, é bloqueada lá (TF909091). O acesso foi feito com a conta externa TKE da pessoa.
- Branch `ilia` criado a partir de `main` (`dca1bd5`), commit `40ddd25`, com dois arquivos novos e nenhum existente alterado:
  - `dataset/ilia_ds_esales_qa_sql.json`: SqlServerTable sobre o `SQL_Server_ESALES_QA`.
  - `pipeline/ilia_PecaProduto_schema.json`: duas atividades Lookup somente leitura (colunas/PK e índices únicos/volume).
- Sem publish, sem merge e sem trigger. O debug é feito pela pessoa no ADF Studio, no branch `ilia`.

## Schema da origem (debug de `ilia_PecaProduto_schema`, 08/11/2026)

- Tabela `dbo.pecaproduto` no `ESALES_QA`: 35 colunas e 650.507 linhas. A PK é `id` (int, `PK_pecaproduto_id`), sem outros índices únicos.
- `dataCriacaoObjeto` e `dataAtualizacao` são `datetime2` e aceitam nulo, o que confirma o `COALESCE` do watermark.
- Colunas com nomes parecidos: `versao` e `version` (bigint); `dataAtualizacaoESales` e `dataAtualizacaoGus`, além de `dataAtualizacao`. O ticket só cita `dataAtualizacao`, então a pergunta ao negócio é se mudanças de custo vindas do SAP ou do GUS atualizam esse campo.
- Colunas `numeric` (`custo`, `custoJSPV`, `custoeSales`, `diferencaCustoESalesSap`) sem precisão no resultado. Confirmar no Copy para não arredondar.
- O debug rodou no AutoResolveIntegrationRuntime (Brazil South), com fila de 7 s e cerca de 1 min faturado por atividade.
