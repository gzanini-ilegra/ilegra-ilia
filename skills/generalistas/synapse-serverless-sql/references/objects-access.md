# Data source, credencial, external table e CETAS

Referências: [external tables](https://learn.microsoft.com/en-us/azure/synapse-analytics/sql/develop-tables-external-tables), [controle de acesso ao storage](https://learn.microsoft.com/en-us/azure/synapse-analytics/sql/develop-storage-files-storage-access-control), [CETAS](https://learn.microsoft.com/en-us/azure/synapse-analytics/sql/develop-tables-cetas), [external tables com identidade gerenciada](https://learn.microsoft.com/en-us/azure/synapse-analytics/sql/tutorial-external-tables-using-managed-identity), [bancos compartilhados com Spark](https://learn.microsoft.com/en-us/azure/synapse-analytics/sql/shared-databases-access-control).

## Acesso ao storage

| Modo | Como | Observação |
|---|---|---|
| Identidade do usuário (passthrough do Entra) | Padrão sem credencial | O usuário precisa de Storage Blob Data Reader (ou superior) ou de ACL no caminho. Login SQL não usa esse modo |
| Identidade gerenciada do workspace | `CREATE DATABASE SCOPED CREDENTIAL c WITH IDENTITY = 'Managed Identity';` | Conceda acesso no storage à identidade do workspace antes |
| SAS | `WITH IDENTITY = 'SHARED ACCESS SIGNATURE', SECRET = '...'` | Não acessa storage privado ou com firewall. O segredo nunca vai para o script versionado |
| Service principal | Credencial com app id | Não funciona com storage protegido por firewall |

Storage com firewall: só identidade do usuário ou identidade gerenciada. A credencial com escopo de banco serve ao `DATA_SOURCE` e às external tables. A credencial de servidor, nomeada pela URL, serve ao `OPENROWSET` sem `DATA_SOURCE`.

```sql
CREATE DATABASE SCOPED CREDENTIAL cred_workspace WITH IDENTITY = 'Managed Identity';
CREATE EXTERNAL DATA SOURCE ds_curated WITH (
    LOCATION = 'https://<conta>.dfs.core.windows.net/<container>/<pasta>',
    CREDENTIAL = cred_workspace
);
```

Para criar credencial é preciso uma master key no banco (`CREATE MASTER KEY`), que é uma operação de administração. Conceder `SELECT` na view e `REFERENCES` na credencial é a forma de dar acesso ao consumidor. Conceder mais que isso é decisão de segurança, não de autoria.

## External table (Parquet comum)

```sql
CREATE EXTERNAL FILE FORMAT ff_parquet WITH (FORMAT_TYPE = PARQUET);
CREATE EXTERNAL TABLE consumo.ext_cadastro (
    id   bigint,
    nome varchar(100) COLLATE Latin1_General_100_BIN2_UTF8
) WITH (LOCATION = 'cadastro/', DATA_SOURCE = ds_curated, FILE_FORMAT = ff_parquet);
```

- O serverless só tem external tables nativas. Hadoop external tables não existem nele.
- Sobre pasta Delta: não suportado (use view, ver [Delta e Parquet](delta-parquet.md)).
- Pasta particionada: as colunas de partição ficam inacessíveis e são ignoradas, exceto em tabelas sincronizadas do Spark. Use view com `filepath()`.
- `LOCATION` termina em `/**` para leitura recursiva.
- Arquivos alterados durante a consulta podem gerar falha ou resultado inconsistente. Combine a janela de escrita do produtor com a de leitura.

## CETAS

`CREATE EXTERNAL TABLE ... AS SELECT` grava o resultado em arquivos Parquet ou CSV novos e cria a tabela sobre eles. Serve para materializar uma referência muito consultada ou uma exportação, e conta como dado processado. Ele não atualiza sozinho nem sobrescreve: para recriar, remova a tabela e os arquivos de destino, o que é uma operação de escrita no lake fora do escopo de autoria. A pasta de destino precisa estar vazia ou não existir.
