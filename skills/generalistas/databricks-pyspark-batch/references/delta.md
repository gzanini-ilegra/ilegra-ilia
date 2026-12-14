# Escolher a gravação e separar retenção

Referências: [substituição seletiva](https://learn.microsoft.com/en-us/azure/databricks/delta/selective-overwrite), [boas práticas Delta](https://learn.microsoft.com/en-us/azure/databricks/delta/best-practices), [projeto Delta Lake](https://github.com/delta-io/delta).

| Contrato da entrada | Alternativa a avaliar |
|---|---|
| Snapshot completo do conjunto inteiro | Substituição integral validada |
| Exportação completa de um período delimitado | `replaceWhere` com predicado explícito |
| Mudanças parciais e chave estável | `MERGE` com chave e desempate definidos |
| Eventos imutáveis realmente novos | Append com controle de identidade/replay |

`replaceWhere` valida o predicado por padrão e substitui o conjunto correspondente atomicamente. Fonte vazia pode remover os registros do intervalo: checar completude, vazio e limites antes da escrita. Não desligar constraint checks para acomodar arquivo fora do contrato. Atomicidade da escrita não significa que schema, contagens e regras de negócio estejam corretos.

Uma exportação parcial não autoriza substituir o ano inteiro. Para exportação completa, evitar reconstruir o destino inteiro com filtro+union apenas para substituir um intervalo; avaliar operação seletiva. Isso é recomendação de desenho, não garantia de performance ou ausência de leitura de arquivos adjacentes.

No MERGE, restringir a busca quando possível. Um filtro temporal errado na condição pode deixar de encontrar uma chave existente e inserir duplicata; a restrição deve ser válida também para os registros do destino. Resolver duplicidade da origem com regra determinística; `dropDuplicates(chaves)` não escolhe necessariamente a versão correta de negócio.

Retenção da tabela, período coberto pela extração e período substituído são contratos independentes. Definir coluna, âncora, fuso, limites, dados atrasados e efeito sobre backfill. Não aplicar janela corrente durante carga histórica sem regra explícita. Exclusão lógica de linhas, remoção física de arquivos por VACUUM e retenção de log/time travel são operações diferentes; não usar VACUUM como retenção de negócio nem reduzir sua proteção sem análise de leitores/concorrência.

Testar reexecução, fronteiras temporais, fonte parcial/vazia, atualização de chave, nulos e consumidor. Para leitores externos, conferir recursos/protocolo Delta suportados; nunca publicar arquivos internos Delta como Parquet comum.
