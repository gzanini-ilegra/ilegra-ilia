# Views sobre Delta e Parquet

Referências: [consultar Delta Lake](https://learn.microsoft.com/en-us/azure/synapse-analytics/sql/query-delta-lake-format), [criar e usar views](https://learn.microsoft.com/en-us/azure/synapse-analytics/sql/create-use-views), [OPENROWSET](https://learn.microsoft.com/en-us/azure/synapse-analytics/sql/develop-openrowset), [consultar Parquet](https://learn.microsoft.com/en-us/azure/synapse-analytics/sql/query-parquet-files), [pastas e vários arquivos](https://learn.microsoft.com/en-us/azure/synapse-analytics/sql/query-folders-multiple-csv-files), [self-help serverless](https://learn.microsoft.com/en-us/azure/synapse-analytics/sql/resources-self-help-sql-on-demand).

## Delta

```sql
CREATE OR ALTER VIEW consumo.vw_vendas AS
SELECT id_venda, dt_venda, valor, cod_loja
FROM OPENROWSET(
    BULK 'vendas/',                -- pasta raiz da tabela, a que contém _delta_log
    DATA_SOURCE = 'ds_curated',
    FORMAT = 'DELTA'
) WITH (
    id_venda   bigint,
    dt_venda   date,
    valor      decimal(18, 2),
    cod_loja   varchar(10) COLLATE Latin1_General_100_BIN2_UTF8
) AS r;
```

Nomes, caminho e tipos são ilustrativos.

- `BULK` aponta para a pasta raiz da tabela. Não use `_delta_log`, um arquivo `.parquet` nem curingas dentro da tabela. Sem `_delta_log`, o caminho não é Delta.
- Tabela particionada: as colunas de partição aparecem sozinhas e um filtro nelas no `WHERE` elimina partições. Não use `filepath()` em Delta, e caminho de pasta personalizado não é suportado.
- Versão do leitor: o serverless lê Delta Lake 1.0. Recursos posteriores do protocolo (deletion vectors, column mapping/renomear colunas, checkpoints v2 e outros) não são suportados. Antes de publicar, confira as propriedades da tabela produtora (`DESCRIBE DETAIL` / `SHOW TBLPROPERTIES` no Databricks). Se o produtor ligar um desses recursos, a view quebra ou lê errado: esse é um contrato entre quem escreve e quem consome.
- Checkpoints: a recomendação é deixar cerca de 10 arquivos JSON de log entre checkpoints (`delta.checkpointInterval`). Log longo sem checkpoint deixa a consulta lenta.

## O que não fazer com a pasta Delta

- External table sobre pasta Delta: não é suportada no serverless. Use view.
- Ler os arquivos Parquet da pasta Delta como Parquet comum (`FORMAT = 'PARQUET'`, curinga `*.parquet`, external table Parquet): a leitura inclui arquivos de versões removidas ou substituídas que ainda não passaram por VACUUM e ignora o log. O resultado duplica ou ressuscita linhas sem erro aparente.
- Publicar a pasta Delta para um consumidor que só lê Parquet: resolva o contrato de consumo (view Delta, CETAS ou exportação Parquet própria) antes.

## Parquet particionado

```sql
CREATE OR ALTER VIEW consumo.vw_eventos AS
SELECT r.filepath(1) AS ano, r.filepath(2) AS mes, r.*
FROM OPENROWSET(
    BULK 'eventos/ano=*/mes=*/*.parquet',
    DATA_SOURCE = 'ds_curated',
    FORMAT = 'PARQUET'
) WITH (id bigint, tipo varchar(30) COLLATE Latin1_General_100_BIN2_UTF8) AS r;
```

`filepath(n)` devolve o n-ésimo curinga e permite eliminar partições quando filtrado com valor constante ou variável. Subconsulta no filtro impede a eliminação. Em JOIN, declare o predicado como `nvarchar`, porque o valor de partição é inferido como `nvarchar(1024)`. Para varrer subpastas recursivamente, termine o caminho com `/**`.

## Revisar

Confira o formato real da pasta (há `_delta_log`?), a versão e as propriedades do protocolo Delta, se o schema está declarado com tipos mínimos, se a eliminação de partição acontece com o filtro que o consumidor usa e se a view sobrevive a uma reescrita da tabela (OVERWRITE, MERGE, OPTIMIZE) sem mudar o resultado.
