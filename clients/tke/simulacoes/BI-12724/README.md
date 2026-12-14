# Simulação cega: BI-12724 PecaProduto (E-SALES)

Objetivo: medir se a demanda pode ser construída só com a definição do ticket e quanto tempo isso leva. Esta é uma simulação, não uma entrega: o ticket original já foi concluído (de 08/10/2026 a 13/10/2026).

## Regras da simulação

- **Entrada permitida:** resumo, descrição, anexos e lista de subtarefas do ticket BI-12724.
- **Entrada proibida até a fase de comparação:** comentários, subtarefas abertas, PRs, commits, branches, pipelines, notebooks e tabelas criados para esta entrega.
- **Nada existente é alterado.** Tudo é novo e fica isolado:
  - Lake de QA (`datalakeqa01`): somente sob a pasta `ilia/`.
  - Data Factory (`DataFactory-tk`): branch Git `ilia`, com artefatos novos de prefixo `ilia_`, sem publish, merge ou trigger ativo.
  - Databricks: notebooks em `/Users/<usuário>/ilia/`, sem jobs e sem tabelas compartilhadas.
- Recursos que já existiam antes de 08/10/2026 (por exemplo, um linked service do e-sales) podem ser lidos, como qualquer pessoa nova no time faria. O que foi criado pela entrega original não pode.

## Entrada lida

| Item | Valor |
|---|---|
| Lido em | 08/11/2026 17:57 (-03:00) |
| Campos | summary, description, attachment (metadados), subtasks (só títulos e status) |
| Anexo | `imagem (80) (1).png`, 10.790 bytes, conteúdo ainda não aberto |
| Comentários | não lidos |
| Subtarefas | BI-12726 Desenvolvimento, BI-12838 Análise de Negócio (não abertas) |

## Cronômetro

| Fase | Início | Fim | Observação |
|---|---|---|---|
| Leitura e refinamento | 08/11 17:57 | 17:58 | ticket lido, 10 lacunas |
| Preflight, origem e branch `ilia` | 17:58 | 18:04 | inclui descobrir linked service e-sales |
| Implementação (desenho, notebooks, pipeline) | 18:04 | 18:22 | inclui schema via debug |
| Testes (Full + incremental) | 18:22 | 18:33 | 2 runs em debug |
| **Total corrido** | 17:57 | 18:33 | **36 min**, dos quais ~10 min foram esperas de login e de execução manual pela pessoa |

Tempo de espera por respostas da pessoa é anotado à parte.

Arquivos: [lacunas.md](lacunas.md).
