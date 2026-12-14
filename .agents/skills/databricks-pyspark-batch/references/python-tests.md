# Python, organização e testes

Fontes: [PEP 8](https://peps.python.org/pep-0008/), [testes PySpark](https://spark.apache.org/docs/latest/api/python/getting_started/testing_pyspark.html) e [testes de notebooks Databricks](https://learn.microsoft.com/en-us/azure/databricks/notebooks/testing).

Separar transformação de DataFrame de leitura/escrita e configuração quando isso permitir teste e reutilização. Manter o notebook como ponto de entrada legível; evitar framework genérico sem necessidade. Passar dependências e parâmetros de negócio explicitamente; organizar módulos, nomes, imports e interfaces conforme convenções Python e do projeto. Anotações de tipo ajudam a leitura, mas não validam schema Spark.

Não criar SparkSession nem acessar storage no import de módulo. Não ocultar exceções para terminar em sucesso. Erros devem informar regra e contagem, sem dados de linha ou credenciais.

Para testar transformações, usar pequenos DataFrames com schema explícito. Comparar valores e schema, incluindo ordem quando ela fizer parte do contrato e tolerância numérica quando justificável. `assertDataFrameEqual` e `assertSchemaEqual` dependem da versão disponível; a documentação introdutória cobre Spark 3.5+. Não presumir a mesma assinatura entre versões.

Escolher casos que distinguem comportamentos: mesma chave em versões conflitantes, fonte vazia, limite de data, mesmo lote executado duas vezes, registro histórico fora da janela e dados novos preservados. Teste de transformação não prova atomicidade Delta, pruning, conectividade ou consumo externo. Para essas propriedades, definir integração específica no escopo autorizado. Não iniciar compute cloud só para validar uma habilidade textual.
