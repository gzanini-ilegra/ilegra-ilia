# Skills, contexto e ferramentas no ILIA

Decisão de organização: 06/11/2026, solicitada pelo usuário.

## Entendimento adotado

Skill é um pacote carregado sob demanda que ensina uma tarefa ou procedimento. Pode ser técnico e reutilizável entre clientes, ou específico de uma organização. Generalista é uma característica de escopo, não um requisito do formato.
Contexto é a informação aplicável à tarefa: fatos, sistemas, padrões, regras de negócio, decisões e requisitos da demanda. Mesmo quando normativo, esse material é fonte de regras, não precisa virar uma skill. Quando carregados pelo agente, ambos ocupam o contexto de execução; aqui a separação física expressa sua responsabilidade e manutenção.
Ferramenta é o mecanismo que executa operações: CLI, SDK, API ou MCP. Instalar a skill não instala automaticamente ferramentas, autentica contas nem concede permissões. O coordenador seleciona os recursos necessários.

## Aplicação na fonte

| Responsabilidade | Local | Exemplo |
|---|---|---|
| Capacidade técnica reutilizável | `skills/generalistas/` | Usar ADF, ADLS, Databricks ou Synapse |
| Procedimento do cliente | `skills/procedimentos/tke/` | Refinar RD020, conduzir uma alteração e registrar evidências |
| Coordenação | `skills/coordenacao/ilia/` | Escolher habilidade, procedimento e documentos pertinentes |
| Contexto do cliente | `clients/tke/` | ADF orquestra notebooks; landing é imutável; CAB antes da publicação |
| Especificação e evidência da demanda | `deliveries/` e RD020 referenciado | Fonte, chave, regra de negócio, aceite e resultado da demanda |
| Ferramentas | CLI/API/MCP disponíveis por operação | Executar uma chamada ADF ou consultar metadados autorizados |

Não chamamos o conjunto TKE de “contexto em forma de skill”: os cinco SKILL.md existentes descrevem procedimentos repetíveis e por isso permanecem habilidades, na categoria procedimento_cliente. Os documentos TKE continuam sendo contexto. Não duplicar regras nos fornecedores; o procedimento consulta a fonte normativa do cliente.

Exemplo: para criar uma carga TKE, o coordenador combina a skill técnica de Data Factory, o procedimento de engenharia, as regras da arquitetura em `clients/tke` e o RD020 da demanda. Em uma pergunta genérica sobre ADF, basta a skill técnica; carregar TKE não é requisito.

## Distribuição

O formato portátil exige cada diretório de habilidade diretamente sob `skills/`. A fonte permanece agrupada; `scripts/build_plugin_distribution.py` gera `dist/ilia` com o layout plano e traduz as referências de projeto e os catálogos. `scripts/install_ilia.py` valida a fonte, executa testes, gera e valida a distribuição e atualiza somente o plugin ILIA. O build mantém os bytes dos arquivos upstream e registra o mapeamento em `.ilia/build.json`.

## Fontes primárias consultadas

- [Agent Skills — visão geral](https://agentskills.io/home): formato permite conhecimento especializado, procedimentos e contexto específico de organizações.
- [OpenAI — Skills](https://developers.openai.com/plugins/concepts/skills): instruções e recursos para fluxos de trabalho repetíveis, complementando ferramentas.
- [Anthropic — Agent Skills](https://www.anthropic.com/research/equipping-agents-for-the-real-world-with-agent-skills): procedimentos e recursos carregados progressivamente.
- [OpenAI — validação de plugins](https://developers.openai.com/plugins/deploy/submission-errors): restrição skill_manifest_nested para o pacote distribuído.

A divisão de pastas é uma decisão de projeto ILIA baseada nessas definições, não uma taxonomia universal imposta pelo padrão.
