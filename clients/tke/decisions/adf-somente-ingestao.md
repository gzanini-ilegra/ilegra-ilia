# ADF só traz o dado para o lake; o tratamento é no Databricks

Origem: decisão do usuário em 09/11/2026, como diretriz da arquitetura ILIA para a TKE. Estado: declarado e em vigor para novos desenvolvimentos no ILIA; ainda não há aceite formal do time ou CAB. Base: Guia TKE v1.0, seção 4 (camadas) e seção 6 (falha por quebra de contrato).

## O padrão

1. **ADF (Copy activity):** lê a origem e grava em `01-landing` o dado como a fonte entregou. Arquivo CSV, Excel ou TXT chega na landing no formato original. Extração de banco grava o resultado da consulta em Parquet na landing, como já faz a carga incremental de banco.
2. **Notebook de staging (Databricks):** lê a landing com schema explícito, limpa, tipa, deduplica e grava em `02-staging`.
3. **Notebook de curated (Databricks):** lê a staging, aplica qualidade e regra de negócio e grava em `03-curated`.

O ADF orquestra: dispara o Copy e depois os dois notebooks, passando os parâmetros. Ele não grava em `02-staging` nem em `03-curated`, não converte o formato de um arquivo que já está na landing e não aplica regra de tipo, limpeza ou negócio.

## Por que trabalhar assim

- **A staging precisa ser a camada tratada.** Um Copy landing → staging só muda o formato. Ele não limpa nem deduplica, e sem mapeamento grava tudo como texto. A staging passa a ser uma cópia da landing e o trabalho dela vai para o notebook de curated, que acaba misturando tipagem, qualidade e negócio.
- **Toda regra fica num lugar revisável.** Tipo, nome de coluna, delimitador, encoding e tratamento de linha inválida ficam no notebook, versionados e revisados no PR. No JSON de mapeamento do ADF essas regras ficam escondidas e ninguém as revisa quando a origem muda.
- **Erro de dado aparece e é tratado.** O notebook separa as linhas fora do contrato (`_rescued_data` ou `columnNameOfCorruptRecord`) e falha a carga conforme a regra de qualidade. No Copy, a linha ruim derruba a atividade sem detalhe ou é descartada em silêncio pela tolerância a falhas.
- **O Parquet do ADF impõe transformações escondidas.** Ele não aceita espaço no nome de coluna, então quem converte já precisa renomear colunas no Copy.
- **Menos custo e menos pontos de falha.** Cada Copy a mais cobra DIU-hora, grava o mesmo dado uma segunda vez e adiciona mais um passo a rastrear pelo `run_id`.
- **Reprocessar é simples.** O notebook relê o arquivo original da landing, que nunca é alterado. Não é preciso refazer uma conversão intermediária.
- **Não há perda de desempenho.** O notebook lê o arquivo bruto uma vez. Dali em diante, staging e curated já são colunares.

## Cargas existentes

O legado é preservado. Cargas em produção que fazem Copy landing → staging não serão reescritas só por causa desta regra. Quando um RD020 de alteração já for mexer na carga, avalie trocar esse Copy por um notebook de staging e registre a decisão no PR.

## Quando o desenvolvedor quiser outro caminho

Desvios são permitidos, mas precisam de justificativa documentada antes do desenvolvimento. Exemplos que podem justificar: arquivo muito grande, compactado num formato que não se divide e relido com frequência; um consumidor que precisa ler o dado bruto em formato colunar antes do Databricks; uma limitação do conector, comprovada por teste.

A justificativa vai:

- na seção técnica do RD020 da demanda;
- na descrição do PR;
- na página Wiki da pipeline, numa seção **Desvio do padrão**.

Ela responde:

1. O que muda em relação ao padrão (qual etapa, qual camada, qual formato).
2. Por que o padrão não atende, com evidência (volume, tempo medido, limitação documentada ou testada).
3. Como ficam a tipagem, a deduplicação e o tratamento de linha inválida.
4. Quem aprovou e quando.

Mesmo com desvio aprovado, o arquivo original continua na landing e o resultado derivado não substitui a staging tratada. Sem justificativa registrada, o desvio é apontado na revisão do PR e não segue para publicação.
