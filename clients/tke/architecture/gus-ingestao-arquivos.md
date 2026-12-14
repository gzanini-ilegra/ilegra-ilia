# GUS por arquivos — contexto confirmado em 06/11/2026

Estado: fatos de metadados verificados + regra declarada pelo usuário. A proposta de template permanece não homologada.

## Conexões e localização

- Azure DevOps: organização `TKE-LATAM`, projeto `TKE BULA Data Analytics`, id `cab2dd9c-90ae-4e1b-926d-7b141aba762f`. Consulta GET do projeto bem-sucedida nesta conversa.
- Repositório ADF: `TKE BULA Data Analytics`, id `73594d97-6924-40b2-b7dc-4892db4d188f`, default `main`. Factory vinculada a esse projeto/repositório.
- Wiki: `TKE-BULA-Data-Analytics.wiki`, id `545cda60-4d94-45ef-92e7-b65b3f6d1ca0`, páginas atuais em `/Documentation/Pipelines`.
- ADF: `DataFactory-tk`, resource group `Data_Lake`, subscription `37833977-5ed7-4c25-bdf3-9a1a791d33fa`, tenant `90b8a405-f80e-44c7-91be-18489eeb6653`. Consulta GET bem-sucedida com seleção explícita da subscription, sem trocar defaults. Ter outra subscription como default não significa ausência de sessão para a TKE.
- Esses fatos não concedem publicação, execução de pipelines, compute ou refresh e não substituem nova verificação quando identidade/escopo mudar.

## Regra esclarecida pelo usuário

Landing é bronze: arquivos originais nunca são alterados ou excluídos. A retenção discutida para o padrão GUS se refere ao tempo/versões de **dados tratados na tabela final**, configurada por carga/tabela na segunda etapa. Exemplos apresentados: últimos 90 dias ou última posição. Não são uma retenção comum aprovada nem regra já escolhida para uma das sete histórias. Etapa 1 de ingestão não executa descarte físico de landing.

## Aprendizados para futuras pesquisas

- Wiki 342 relaciona DIVN Mapa Instalação ao workspace SA_BR_DIIN: a diferença de siglas por componente não prova inconsistência.
- Wiki 1320 (DLOG 56a84 new), com BI-12587, documenta `gusbi-pecce-ano.csv`, não `.p` como arquivo de ingestão. Formato `.p` segue não confirmado.
- Wiki 284 (DIMD Produção de Vendas) identifica geração RPA e XLSX. Não catalogar automaticamente como extração GUS direta só pelo agrupamento das histórias.
- Wiki 527 e pipeline publicada `GUS CTC Execucao de Obras` mostram duas entradas Global/LAS. Publicado e JSON main consultado ainda não têm parâmetros de data; a refatoração BI-12672 descrita no resumo precisa ser localizada.
- BI-11873/56382 tem duas candidatas de pipeline; não escolher sem confirmar notebook/configuração. Wiki 312 documenta retenção OPT Num + Filial + HistPosição, mas nomes exatos e desempate dependem do código/schema.
- Retenção da tabela final, janela do arquivo extraído e janela substituída no processamento são contratos diferentes.
- Configuração externa já existe em JSON e tabelas de controle Synapse, sem contrato uniforme. Parâmetros de notebook DLOG corrente (`data_path`) e histórico (`date_path`) diferem.

Origem: declaração do usuário nesta conversa; APIs GET ADF/Azure DevOps em 06/11/2026; Wikis 284, 287, 296, 310, 312, 342, 349, 527 e 1320; Guia TKE v1.0, seções 3–7. Git main observado: `6ae7c96380db0630842553fcf63e43306a8a2b89`.

A proposta foi registrada como evidência de pesquisa. Nenhuma carga foi executada e não houve alteração remota.

## Correcoes posteriores da mesma conversa — 06/11/2026

Origem: instrucoes explicitas do usuario, estado declarado para esta demanda.

- Fluxo pretendido: trigger ADF → config em 05-system/pipeline_config → origem indicada no config → landing → Notebook activity Databricks com parametros. A proposta inicial de lista externa de lotes e tres pipelines foi substituida na branch por uma pipeline. Nao redesenhar esse fluxo sem necessidade demonstrada.
- Entrega de notebook significa codigo operacional; a instrucao de nao escrever no ambiente oficial restringe execucao/publicacao, nao o preparo de codigo real de persistencia para revisao. Os notebooks demonstrativos produzidos antes nao satisfazem essa entrega e continuam pendentes de substituicao operacional.
- Usuario autorizou sobrescrever o mesmo nome no mesmo destino yyyy/MM/dd ao repetir ingestao corrente/historica. E excecao da demanda a preservacao imutavel inicialmente declarada, nao mudanca global do guia. Reprocessamento da proposta continua relendo landing.
- Datas/anos e eventual ID eram exemplos. Configurar cobertura temporal, modo, retencao e verificacoes conforme cada carga; nao impor ID ou descartar linhas iguais sem regra.
- A convivencia de ano corrente com historicos avulsos foi discutida. Lista persistente de periodos protegidos foi proposta pelo agente; ainda nao e uma politica aprovada para todas as cargas.
- Alteracoes Git autorizadas ocorreram na branch feature/gus-ingestao-arquivos-proposta-20261106 do repositorio ADF, ultimo commit registrado nesta revisao bf90e6f6f359b00accd79267cad8d9903fe0280f. Nenhuma publicacao ADF ou execucao de notebook foi realizada pelo agente nesta demanda. A afirmacao anterior de ausencia de alteracao remota descrevia somente a pesquisa inicial.

## Simplificacao confirmada apos leitura dos exemplos — 06/11/2026

Origem: instrucao do usuario nesta conversa e leitura estatica via perfil tke-prd explicitamente escolhido. Estado: direcao declarada pelo usuario; observacoes estruturais verificadas, sem execucao.

O padrao comum e a pipeline ADF, que pode receber o caminho do notebook. Nao e necessario um notebook universal para todas as cargas. Cada notebook pode receber apenas caminho de entrada e tipo retencao/historico, com parametros adicionais especificos quando necessarios. O config de tabelas/schemas criado para o motor generico anterior nao e requisito do usuario. Nao o reintroduzir automaticamente.

Foram lidos em memoria os 18 notebooks de /Data Lake Structuring, incluindo QA. QA32 nao tem widgets e le Parquet de staging; MC9 usa variant DEP/ITEM, com join especifico entre dados e cabecalhos. Sua deduplicacao de cabecalhos nao e regra geral para dados GUS. Nao declarar que exemplos legados ja suportam caminho/tipo sem adaptacao.

A revisão foi estrutural, sem persistir cópia integral das fontes, executar notebooks ou alterar o ADF.
