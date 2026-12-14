# Conjuntos de dados parametrizados por origem

Estado: **análise de metadados verificada em 08/11/2026 + direção declarada pelo usuário**. A regra de reutilização ainda é proposta; nenhum dataset foi alterado.

## Direção declarada

Os conjuntos de dados (datasets) do ADF devem ser parametrizados por origem/sistema e alimentados pelo `05-system/pipeline_config`. Hoje existem muitos datasets de origem e destino feitos só para uma pipeline, com arquivo, pasta ou tabela escritos no próprio dataset (hard-coded), quando poderiam reaproveitar os de outras pipelines. Isso é considerado errado. Ao planejar uma carga nova, o desenvolvedor deve:

- ver se já existe um conjunto de dados configurado para aquela origem e se ele serve para o arquivo;
- se não servir, pedir a adequação, testada em QA, em vez de criar outro dataset fixo.

## Fatos (DataFactory-tk, GET no ARM, 08/11/2026)

| Item | Valor |
|---|---|
| Datasets | 749 |
| Fixos (local escrito no dataset) | 380, dos quais 328 usados por uma única pipeline |
| Mistos (parte fixa, parte parâmetro) | 297 |
| Parametrizados | 59 |
| Linked services parametrizados | 14 de 113 |
| Servidor GUS `\\vmdbppeusl002\gus` | 61 datasets, 57 fixos, 52 exclusivos; dois linked services (`SRVPRGSPRD01_GUS`, `SRVPRGSPRD02_GUS`) para o mesmo servidor |
| GUS em QA | `\\vmdbpneusl002\gus` (`SRVPRGSQA01_gus`) |

Datasets genéricos já em uso, com parâmetros e linked service `SHIR_FileServer` (`ServerAndShare`, `Username`, `SecretName`):

- **Origem:** `SHIR_Binary` em 135 pipelines, `SHIR_CSV` em 15 e `SHIR_Excel` em 9.
- **Data Lake:** `ADLS_Binary` em 189 pipelines, `ADLS_Parquet` em 165, `ADLS_JSON` em 136 (é o dataset do config), `ADLS_CSV` em 89 e `ADLS_Excel` em 69.
- **Cópias QA:** `ADLS_JSON_QA` e `ADLS_Binary_QA`.

Também há parametrizados presos a um servidor, como `SHIR_Binary_SRVFLS02_Docs_FOB`, que repetem o papel do genérico.

## Contrato do config já usado

A atividade Lookup Config lê `05-system/pipeline_config/@{pipeline().Pipeline}.json` pelo `ADLS_JSON`. Por isso, **o nome do arquivo de config é exatamente o nome da pipeline**. A pipeline `GUS CTC Execucao de Obras` mostra o formato:

- `source` e `sink`, com um sufixo por arquivo adicional (por exemplo, `source_las`);
- `notebook.path`;
- `consumo a jusante`.

Conforme o usuário, o bloco consumo a jusante é **informativo** por enquanto. Atualizar dataflow pela pipeline depende de testes e preparação do ambiente antes de entrar no processo de engenharia.

## Como o ILIA usa isso

- **Aba Conjuntos de dados:** tem o filtro Fixos.
- **Nova carga:** na etapa Origem, mostra os datasets reutilizáveis para o servidor informado, quem já lê o mesmo arquivo e quantos datasets fixos existem lá. Quando nada serve, orienta pedir a adequação em QA.

Origem: instrução do usuário em 08/11/2026; definições do ADF (pipelines, datasets, triggers, linked services) via GET; pipeline e config `GUS CTC Execucao de Obras` lidos em 08/11/2026.
