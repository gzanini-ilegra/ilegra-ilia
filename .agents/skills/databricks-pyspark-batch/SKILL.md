---
name: databricks-pyspark-batch
description: "Desenvolva e revise Python/PySpark batch no Databricks com foco em custo de leitura, shuffle, gravacao Delta, idempotencia e testes. Use em notebooks ETL, backfills e tuning batch; para streaming use a habilidade dedicada."
---

# Python e PySpark batch no Databricks

Habilidade generalista curada pelo ILIA a partir de fontes oficiais. Não é uma skill publicada pelo Databricks ou Apache. Não contém regras de cliente; contratos e restrições de consumidores vêm da demanda. Referências verificadas em 06/11/2026; nenhum repositório upstream foi instalado ou executado por esta habilidade.

## Escolher a abordagem

Antes de sugerir tuning, identificar Runtime/Spark/Python, formato real do destino, chave/granularidade, volume, seletividade, arquivos e consumidores. Distinguir snapshot completo, alterações parciais, backfill e retenção. Informação ausente pode ficar como hipótese; não inventar benchmark ou ganho percentual.

- Desenvolvimento/manutenção Python e testes: ler [Python e testes](references/python-tests.md).
- Lentidão, scans repetidos, shuffle ou memória: ler [Plano e custo](references/performance.md).
- Histórico, merge, substituição e retenção: ler [Gravação Delta](references/delta.md).
- Origem e limites das referências: [Fontes oficiais](references/sources.md).

Usar apenas as referências necessárias. Verificar a documentação da versão do Runtime antes de recomendar recurso recente; `/latest/` pode descrever Spark que o ambiente ainda não suporta. Streaming, SDK/CLI e Unity Catalog têm habilidades próprias; não impor essas dependências para transformações batch locais.

## Revisar o trabalho real

1. Mapear leituras, transformações, ações e escrita; identificar o conjunto mínimo de dados afetado e os invariantes de negócio.
2. Separar observação estática de evidência de execução. `explain("formatted")` ajuda a inspecionar o plano; scans, arquivos/bytes, shuffle, spill, skew e duração precisam de métricas da execução apropriada.
3. Corrigir primeiro leitura/gravação excessiva e semântica incorreta. Avaliar depois layout, joins, cache e configurações; não aplicar receita fixa de repartition/broadcast/cache/OPTIMIZE.
4. Preservar schema, desempate determinístico, idempotência e regras de retenção. Uma otimização que perde registros, funde versões de negócio ou muda consumidores é mudança de contrato.
5. Entregar justificativa, código no escopo pedido, validação realizada e limites. Sem execução medida, descrever benefício esperado e o que o comprovaria.

## Artefato solicitado e permissao de execucao

Distinguir o conteudo do artefato da permissao de executa-lo. "Nao escrever no ambiente oficial", "nao executar em producao" e equivalentes restringem a operacao remota; nao exigem remover leitura/escrita do codigo preparado para revisao. Quando a entrega solicitada e um notebook operacional, implementar o fluxo real, inclusive chamadas de persistencia necessarias, sem executar/publicar fora do escopo autorizado. Explicar "codigo preparado, nao executado"; nao chamar esse artefato de dry-run intrinsecamente seguro.

Somente quando a pessoa pedir explicitamente um exemplo sem operacoes de escrita no proprio codigo, ou um simulador/dry-run, produzir essa modalidade. Um simulador deve ser identificado como tal e nao substituir silenciosamente a implementacao pedida.

No artefato operacional, parametros, transformacoes, validacoes e gravacao precisam ser codigo executavel. Planos impressos, instrucoes para IA, pseudocodigo e listas de pre-condicoes ficam na documentacao da entrega. Comentarios de codigo explicam comportamento ou decisoes; nao substituem etapas implementadas. Se faltar um binding ou contrato indispensavel, identificar exatamente a lacuna e completar o trabalho independente, sem declarar notebook operacional concluido.

Anos, datas, IDs e regras apresentados como exemplos nao se tornam requisitos fixos. Confirmar o contrato pelas fontes existentes; usar configuracao para variacoes previstas. Nao presumir chave de negocio, unicidade de linha, exportacao completa, excecao de retencao ou aprovacao de uma politica com base em um exemplo. Operacoes reais seguem a autorizacao da tarefa e a politica de seguranca do pacote.
