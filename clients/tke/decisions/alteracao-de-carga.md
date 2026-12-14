# Alteração de carga começa pela descoberta do que já existe

Origem: instrução do usuário em 10/11/2026, depois de uma alteração de pipeline/notebook que foi conduzida como demanda nova (sem teste de acesso e sem leitura do que já existia) e ficou difícil de fazer. Estado: **declarado** para o trabalho do ILIA na TKE; sem aceite formal do time TKE. Escopo: demandas que mudam uma carga que já roda (pipeline ADF, notebook Databricks, config do lake ou tabela final).

## Regra

1. **Triagem.** Nova demanda segue o Guia de Padrões e Convenções TKE (landing → staging → curated; [ADF só traz o dado para o lake](adf-somente-ingestao.md)). Alteração segue o procedimento `ilia-alterar-carga-tke`.
2. **Descoberta obrigatória antes de desenvolver**, nesta ordem:
   1. preflight de acesso (ferramentas, identidade/tenant, permissão de leitura em ADF, Databricks, ADLS e Synapse), sem iniciar compute, carga, trigger ou refresh;
   2. leitura do que já existe: pipeline (atividades, parâmetros, gatilhos, dependências), notebooks, config do lake, tipo de carga (full/incremental, watermark, frequência), retenção, histórico e consumidores;
   3. conferência na origem de que as informações pedidas existem: esquema e COUNT por padrão (`scripts/security/schema_probe.py`), leitura de dados só com o sim da pessoa (ver `SECURITY.md`);
   4. hipóteses verificáveis e plano de teste com os dados de DEV/QA;
   5. impacto na lógica, nos cenários e usuários (com alternativas de desenho) e nos dados.
3. **Backfill é pergunta explícita.** Toda alteração registra se a mudança vale só para as próximas cargas ou também para o que já foi carregado, e como fica o histórico (nulo, valor padrão, reprocessamento por período). Sem essa resposta, a alteração não está pronta para desenvolver.
4. **Cobertura, menor solução e ponto de parada** (acrescentado em 13/11/2026, origem: instrução do usuário depois de uma alteração em que o agente gastou cerca de 2 horas num desenvolvimento complexo e criou pastas na raiz do repositório no DevOps, quando 2 das 3 colunas pedidas já existiam no conjunto de dados e a terceira era só mapear um campo que a API já devolvia):
   1. para cada item pedido, conferir primeiro se já existe no destino (tabelas da carga e views de consumo, por esquema) e só depois na origem;
   2. classificar o tamanho (nada a fazer, mapeamento, lógica nova, carga nova) e usar o menor que atende; tamanho maior exige motivo escrito;
   3. entregar descoberta e plano com os arquivos exatos e esperar o sim da pessoa antes de criar qualquer arquivo ou pasta;
   4. gravar só nos caminhos que a carga já usa; pasta nova ou arquivo na raiz só com caminho aceito; rascunhos da descoberta não vão para o repositório de produto.
5. **Só então** plano de alteração e implementação, com evidências, PR e Wiki pelo [fluxo de entrega](fluxo-entrega-devops.md).

## Pausa de agendamentos no ADF

Quando a demanda só muda o agendamento, delimite a descoberta ao critério que identifica os alvos, à configuração publicada dos gatilhos e ao efeito da pausa nos consumidores. Registre se DEV/QA se refere à API de origem, à credencial, à execução da carga ou ao destino. O RD020 define qual desses critérios decide o escopo. Use tickets anteriores como referência e confirme os alvos pelo estado atual.

Busque o critério nas definições das pipelines e nas referências relevantes de datasets, linked services e configurações. Cruze os resultados com os gatilhos publicados e as chamadas entre pipelines. Registre o estado de cada gatilho, as dependências compartilhadas, os candidatos excluídos e o motivo. Para o aceite técnico, confira o diff e o estado publicado por metadados, sem rodar cargas. No RD020 modelo 2, registre o efeito sobre a atualização dos consumidores, a decisão sobre histórico e backfill e as condições de retomada. Campos de schema, watermark, retenção e testes de nova autenticação só entram quando a mudança os afeta.

A implementação segue branch própria a partir de main, PR, revisão e publicação aprovada. Uma alteração direta no ADF publicado, inclusive pausa ou reativação de gatilho, exige pedido explícito para aquela ação e aqueles alvos.


## Por que trabalhar assim

- Uma alteração herda contratos que já têm consumidores: tabela Delta, views no Synapse, modelos consumo a jusante. Mudar sem ler esses contratos quebra quem consome.
- Testar o acesso antes evita descobrir no meio do desenvolvimento que falta permissão em um dos recursos.
- Coluna nova sem decisão de backfill deixa o histórico inconsistente (metade nula, metade preenchida) sem que ninguém tenha decidido isso.
- Conferir a origem antes evita implementar um campo que não existe ou tem outro nome.

## Legado

A alteração respeita o desenho atual da carga. Se a carga legada não segue o guia (ex.: Copy que grava staging), a troca para o padrão é avaliada e registrada no PR; não é feita só por ser alteração, nem bloqueia a entrega.

## Onde está aplicado

- Procedimento: `skills/procedimentos/tke/ilia-alterar-carga-tke/SKILL.md`.
- Refinamento: `ilia-refinar-rd020` pede os itens da descoberta no modelo de alteração de carga (RD020 modelo 2).
- Papéis: analista de demanda, engenheiro de dados, arquiteto de integração e validador de qualidade.
- Monitor do ILIA: aba **Alteração de carga** (protótipo; nada é gravado nos ambientes) e modelo de tarefa "Alteração de carga" na aba Engenharia.
