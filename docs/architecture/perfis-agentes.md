# Perfis de agentes e passagem de trabalho

Revisão 0.5.4, 06/11/2026. Origem: solicitação do usuário para tornar os perfis menos vagos. Estado: instruções implementadas; eficácia operacional depende de avaliação em demandas reais.

Os seis perfis são mantidos em `.codex/agents/`. A conversa principal coordena o trabalho, escolhe o papel necessário e consolida a entrega. Não há obrigação de percorrer todos os papéis nem agentes permanentes executando. Uma mesma execução pode usar várias skills; avaliação independente exige execução por avaliador distinto do implementador.

## Fronteiras dos papéis

| Perfil | Pergunta que deve resolver | Entrega que permite continuar | O que devolve a outro papel |
|---|---|---|---|
| [analista_demanda](../../.codex/agents/analista_demanda.toml) | Qual comportamento o negócio espera e como reconhece o resultado? | Escopo, regras com fontes, critérios e prontidão da etapa | Contrato técnico ao arquiteto |
| [arquiteto_integracao](../../.codex/agents/arquiteto_integracao.toml) | Como produtor e consumidor vão funcionar juntos, inclusive após falha? | Interfaces, decisões, dependências e validação da integração | Regra ambígua ao analista; implementação ao engenheiro |
| [engenheiro_dados](../../.codex/agents/engenheiro_dados.toml) | Como implementar o contrato e demonstrar o comportamento alterado? | Código, verificações, operação/recuperação e pendências | Mudança de contrato ao arquiteto; regra ausente ao analista |
| [validador_qualidade](../../.codex/agents/validador_qualidade.toml) | Que critérios foram efetivamente demonstrados nesta versão? | Matriz de cenários e evidências, falhas e cobertura pendente | Defeito ao implementador; esperado ambíguo ao analista |
| [revisor_tecnico](../../.codex/agents/revisor_tecnico.toml) | O mecanismo introduz defeitos ou quebra contratos? | Achados com condição, impacto e localização; limites do parecer | Correções ao implementador; cenários operacionais ao validador |

## Contrato de entrada e devolutiva

A coordenação fornece objetivo e critérios, fontes/versões, interfaces afetadas, arquivos sob responsabilidade, operações permitidas, saída esperada e condição de parada. Não copiar todo o contexto do cliente se o recorte já for suficiente. Para TKE, transmitir as seções necessárias do guia e do RD020; arquivos existentes em disco não equivalem a contexto recebido.

Cada perfil devolve resultado, estado da tarefa, artefatos e evidências, decisões/hipóteses ainda abertas, pendências e destinatário/próxima ação. O formato é proporcional à tarefa; uma pequena correção não exige um conjunto de documentos novos. Usar IDs reais quando disponíveis; rótulos locais devem ser identificados como provisórios.

| Situação | Uso |
|---|---|
| Concluído | O objetivo atribuído foi atendido dentro do escopo e a evidência declarada foi obtida |
| Parcial | Há resultado utilizável, mas uma parte ou evidência ainda está pendente |
| Bloqueado | Um pré-requisito concreto impede o restante da tarefa; informar a decisão ou recurso necessário |

Esses estados descrevem a entrega do papel, sem alterar estados do host. Nos testes, usar passed, failed, not_run ou blocked, vinculados a cenário, versão e ambiente. Uma avaliação pode estar concluída e registrar testes falhos. Um código pode estar implementado localmente com QA ainda não executado. Não apresentar um estado como prova do outro.

## Exemplo de coordenação

Em uma alteração incremental ADF/Databricks, o analista esclarece chave, janela e regra de correção tardia. O arquiteto define parâmetros, watermark, política de retry e contrato de publicação. A coordenação atribui arquivos distintos aos implementadores somente quando as interfaces estiverem definidas. O engenheiro implementa a fatia e verifica a reexecução da mesma janela. O revisor procura caminhos que dupliquem ou apaguem dados; o validador confronta os resultados com os critérios.

Numa alteração de pipeline ou notebook que já existe, a descoberta vem antes de qualquer papel implementar ([decisão](../../clients/tke/decisions/alteracao-de-carga.md), procedimento `ilia-alterar-carga-tke`): o analista separa nova demanda de alteração e pergunta a decisão de backfill; o engenheiro testa o acesso, lê pipeline, notebooks, config e consumidores e confere a origem; o arquiteto avalia schema evolution, MERGE, retenção e ordem de publicação a partir do contrato atual; o validador confere que a descoberta e a decisão de backfill existem e valida também o que não deveria mudar.

Se o notebook alterar um parâmetro compartilhado, o engenheiro devolve a decisão ao arquiteto e à coordenação antes de ajustar unilateralmente o contrato. Se a validação identificar divergência, o implementador corrige e renova a evidência afetada. Não há retorno automático a todas as etapas nem repetição integral de testes sem motivo.

## Disponibilidade e limites

O build inclui os perfis na distribuição, mas a presença de `.codex/agents/` no plugin não comprova que o host registre esses papéis em qualquer pasta. A coordenação deve verificar a capacidade efetiva da sessão e fornecer as instruções do perfil ao agente acionado. Não prometer ativação automática pela menção a @ILIA.

Os perfis não concedem IAM, ferramentas ou autorização cloud. Não alteram modelos, sandbox ou configurações globais. Produção, CAB, aprovação e merge mantêm o fluxo estabelecido. Validação local do pacote verifica consistência e empacotamento; não comprova execução dos papéis, integração cloud ou aceite do negócio.
