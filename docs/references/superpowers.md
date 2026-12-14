# Superpowers — catálogo de referência

Consulta: **06/11/2026**. Repositório: [obra/superpowers](https://github.com/obra/superpowers). Licença: MIT. Revisão consultada: `22f0b463e7a5e579904dd6211a520321035526f7`. Inventário: 15 habilidades encontradas sob skills/.

## Como usar esta referência

Esta biblioteca é uma fonte comunitária de métodos de desenvolvimento, separada das skills oficiais Microsoft/Databricks e das decisões TKE. O catálogo informa o que existe e quando pode ser útil; não carrega ou instala as habilidades automaticamente e não torna suas instruções obrigatórias no ILIA.

Somente **dispatching-parallel-agents** está instalada no pacote; sua revisão efetivamente instalada e os hashes continuam em capabilities/upstream.lock.json. A revisão desta consulta pode ser diferente: pesquisar o catálogo não atualiza a dependência instalada.

Antes de admitir outra habilidade, ler SKILL.md e dependências, conferir licença/revisão, compatibilidade com o host, efeitos de scripts/hooks e adequação ao caso. Comparar com os procedimentos ILIA já disponíveis para evitar duplicação de contexto. Registrar a origem, fixar revisão e validar a instalação no pacote. Não instalar plugin inteiro, framework, hooks ou configuração global por consequência de consultar esta página.

## Habilidades e casos de uso

Os casos de uso e os pontos de entrada ILIA são uma orientação de seleção deste projeto, não uma afirmação de equivalência completa entre os procedimentos.

| Habilidade upstream | Quando consultar | Situação no ILIA | Entrada local relacionada |
|---|---|---|---|
| [brainstorming](https://github.com/obra/superpowers/blob/22f0b463e7a5e579904dd6211a520321035526f7/skills/brainstorming/SKILL.md) | Explorar problema, alternativas e desenho antes da implementação. | Referência; não instalada | [ilia-guiar-demanda](../../skills/procedimentos/gerais/ilia-guiar-demanda/SKILL.md) |
| [diagnosing-superpowers](https://github.com/obra/superpowers/blob/22f0b463e7a5e579904dd6211a520321035526f7/skills/diagnosing-superpowers/SKILL.md) | Investigar sessões Superpowers com repetição, planos ignorados, custo alto ou execução inadequada; avaliar o contexto e as dependências antes de usar. | Referência; não instalada | ilia-coordenar-tarefas (triagem local; não substitui o diagnóstico do framework) |
| [dispatching-parallel-agents](https://github.com/obra/superpowers/blob/22f0b463e7a5e579904dd6211a520321035526f7/skills/dispatching-parallel-agents/SKILL.md) | Dividir tarefas independentes por domínio, com contexto focado e integração. | Instalada; conteúdo upstream preservado | [ilia-coordenar-tarefas](../../skills/procedimentos/gerais/ilia-coordenar-tarefas/SKILL.md) |
| [executing-plans](https://github.com/obra/superpowers/blob/22f0b463e7a5e579904dd6211a520321035526f7/skills/executing-plans/SKILL.md) | Executar um plano em etapas e verificar progresso/dependências. | Referência; não instalada | [ilia-conduzir-sdd](../../skills/procedimentos/gerais/ilia-conduzir-sdd/SKILL.md) |
| [finishing-a-development-branch](https://github.com/obra/superpowers/blob/22f0b463e7a5e579904dd6211a520321035526f7/skills/finishing-a-development-branch/SKILL.md) | Avaliar como finalizar uma branch e entregar trabalho revisável. | Referência; não instalada | [ilia-pr-wiki-devops](../../skills/procedimentos/gerais/ilia-pr-wiki-devops/SKILL.md) |
| [receiving-code-review](https://github.com/obra/superpowers/blob/22f0b463e7a5e579904dd6211a520321035526f7/skills/receiving-code-review/SKILL.md) | Entender feedback de revisão, conferir evidência e responder/corrigir. | Referência; não instalada | [ilia-validar-entrega](../../skills/procedimentos/gerais/ilia-validar-entrega/SKILL.md) |
| [requesting-code-review](https://github.com/obra/superpowers/blob/22f0b463e7a5e579904dd6211a520321035526f7/skills/requesting-code-review/SKILL.md) | Preparar contexto e solicitar revisão de uma alteração. | Referência; não instalada | [ilia-validar-entrega](../../skills/procedimentos/gerais/ilia-validar-entrega/SKILL.md) |
| [subagent-driven-development](https://github.com/obra/superpowers/blob/22f0b463e7a5e579904dd6211a520321035526f7/skills/subagent-driven-development/SKILL.md) | Conduzir implementação com tarefas delegadas e revisões. | Referência; não instalada | [ilia-coordenar-tarefas](../../skills/procedimentos/gerais/ilia-coordenar-tarefas/SKILL.md) |
| [systematic-debugging](https://github.com/obra/superpowers/blob/22f0b463e7a5e579904dd6211a520321035526f7/skills/systematic-debugging/SKILL.md) | Investigar causa de falhas por hipóteses e evidências antes de corrigir. | Referência; não instalada | [ilia-investigar-falhas](../../skills/procedimentos/gerais/ilia-investigar-falhas/SKILL.md) |
| [test-driven-development](https://github.com/obra/superpowers/blob/22f0b463e7a5e579904dd6211a520321035526f7/skills/test-driven-development/SKILL.md) | Desenvolver comportamento verificável pelo ciclo teste que falha, correção e refatoração. | Referência; não instalada | [ilia-testar-por-risco](../../skills/procedimentos/gerais/ilia-testar-por-risco/SKILL.md) |
| [using-git-worktrees](https://github.com/obra/superpowers/blob/22f0b463e7a5e579904dd6211a520321035526f7/skills/using-git-worktrees/SKILL.md) | Isolar trabalhos por árvores e branches Git vinculadas. | Referência; não instalada | [ilia-isolar-git](../../skills/procedimentos/gerais/ilia-isolar-git/SKILL.md) |
| [using-superpowers](https://github.com/obra/superpowers/blob/22f0b463e7a5e579904dd6211a520321035526f7/skills/using-superpowers/SKILL.md) | Entrada e regras de seleção do framework Superpowers. | Referência; não instalada | [ilia](../../skills/coordenacao/ilia/SKILL.md) |
| [verification-before-completion](https://github.com/obra/superpowers/blob/22f0b463e7a5e579904dd6211a520321035526f7/skills/verification-before-completion/SKILL.md) | Conferir evidência antes de afirmar que uma tarefa foi concluída. | Referência; não instalada | [ilia-validar-entrega](../../skills/procedimentos/gerais/ilia-validar-entrega/SKILL.md) |
| [writing-plans](https://github.com/obra/superpowers/blob/22f0b463e7a5e579904dd6211a520321035526f7/skills/writing-plans/SKILL.md) | Escrever plano com passos, arquivos e verificações concretas. | Referência; não instalada | [ilia-conduzir-sdd](../../skills/procedimentos/gerais/ilia-conduzir-sdd/SKILL.md) |
| [writing-skills](https://github.com/obra/superpowers/blob/22f0b463e7a5e579904dd6211a520321035526f7/skills/writing-skills/SKILL.md) | Criar, revisar e avaliar instruções e recursos de habilidades. | Referência; não instalada | skill-creator do host, quando disponível |

## Cuidados para o nosso fluxo

- SDD usa RD020 como especificação de negócio TKE; o uso de TDD é proporcional ao risco. Consultar uma metodologia não cria uma especificação concorrente.
- Escrita de planos, execução e debug podem depender de outras skills upstream. Avaliar dependências antes de copiar somente um diretório.
- Worktrees não isolam credenciais, dados ou cluster QA. Não adotar commits, instalação de dependências ou limpeza destrutiva como rotina universal.
- Verificar antes de concluir é um princípio útil; repetir toda a suíte sem mudança ou preocupação concreta pode desperdiçar trabalho. Selecionar evidência suficiente pelo impacto.
- Paralelismo pode aumentar tokens totais. A coordenação decide pelo ganho de caminho crítico, independência e custo de contexto; não há economia garantida.
- Fechamento de branch deve respeitar Azure Repos/Wiki e aprovação/merge humanos. Referências que oferecem merge ou publicação automática não alteram esse limite.
- using-superpowers é uma entrada do framework upstream, não substitui AGENTS.md, o coordenador ILIA ou a política de segurança do pacote.

## Manutenção

Reconsultar o repositório quando houver uma necessidade concreta ou uma revisão deliberada do catálogo. Registrar data e revisão consultadas, preservar a distinção entre descoberta, avaliação e instalação e atualizar a documentação geral. Nenhum indicador de popularidade substitui revisão técnica ou validação no ambiente.
