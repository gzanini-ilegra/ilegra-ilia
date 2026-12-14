# Fluxo alvo TKE

O Guia de Padrões e Convenções TKE define o fluxo para novos desenvolvimentos. A demanda RD020 seleciona o caminho necessário. Uma alteração de carga existente começa antes pela descoberta do que já roda (acesso, pipeline, notebooks, config, carga, retenção, consumidores, impacto e backfill): ver [alteração de carga](../decisions/alteracao-de-carga.md).

1. ADF usa SHIR/conector ou integração aprovada para escrever em 01-landing, no formato em que a fonte entrega. O ADF não grava staging nem curated e não converte arquivos já gravados na landing. Veja [ADF só traz o dado para o lake](../decisions/adf-somente-ingestao.md) para o motivo e para como justificar um desvio.
2. Notebook de staging lê landing e escreve dados limpos, tipados e deduplicados em 02-staging.
3. Notebook de curated lê staging, aplica o módulo comum de qualidade e as regras de negócio, e escreve em 03-curated.
4. O contrato de publicação define arquivos/URI, formato e mecanismo SQL suportado para consumo Synapse.
5. consumo a jusante usa Synapse, modelo semântico, dataflow e gateway quando necessários. ADF/Function App integram refresh conforme o contrato aprovado.

SHIR, Azure Files e gateway consumo a jusante são componentes diferentes. Dataflow ADF Gen1 e Fabric Gen2 também são diferentes. Histórico, incrementalidade e retenção dependem do RD020.

O usuário informou um cluster utilizado e mounts para acesso ADLS: são contexto declarado, sem IDs ou mapeamentos inventados. Não executar mount/unmount nem iniciar compute para preencher este documento.

Para os detalhes de qualidade e consumo, consultar `../../../docs/architecture/ilia-arquitetura.md`.
