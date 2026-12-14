# Fluxo de entrega TKE em Azure DevOps

Origem: instrução do usuário em 06/11/2026. Estado: declarado pelo usuário para o trabalho no ILIA; não representa nova aprovação corporativa nem prova de conectividade.

- Usar Git hospedado no Azure DevOps/Azure Repos para o desenvolvimento do cliente. O código de implantação da TKE fica no Azure Repos. O futuro catálogo GitHub está descrito na seção de fechamento. Repositórios públicos de fornecedores continuam referências técnicas.
- Documentar pipelines no Wiki Azure DevOps existente. O tipo (Wiki de projeto ou publicado de código), organização/projeto/repo/branch/path e revisores são informações operacionais a confirmar por demanda.
- Preparar desenvolvimento até PR legível, com problema, mudança, critérios/evidências e situação da documentação. Aprovação e merge cabem ao humano. Não habilitar auto-complete nem contornar políticas como consequência da criação do PR.
- Preservar REQ/Jira/RD020 conforme o processo existente; usar Azure Repos não migra automaticamente o backlog para Boards.
- SDD orienta a demanda com RD020 como especificação de negócio; perguntas construtivas e atualização do conhecimento usam fontes, escopo e estado.

O guia continua sendo a arquitetura alvo e CAB/publicação manual mantêm seus controles. Essas definições não fornecem acesso, IDs, credenciais ou autorização de publicação externa nesta tarefa de aprimoramento do pacote.

## Fechamento e aprendizado das demandas

Origem: instrução do usuário em 13/11/2026, a partir do fechamento do BI-12953. Estado: processo declarado para o ILIA. Repositório GitHub previsto para uma etapa futura.

1. **Fechar com aceite.** Quando o usuário ou responsável declarar a demanda concluída com sucesso, registre REQ/Jira, escopo aceito, evidências, referência ao RD020 e ao PR e data do aceite. Indique o que foi efetivamente verificado e o que ainda depende de publicação, validação de negócio ou outra verificação. Se uma verificação estiver pendente, preserve esse estado no registro mesmo com o aceite da entrega.
2. **Extrair o que muda a próxima demanda.** Compare o pedido original, o RD020 final e as evidências. Registre a informação que faltava para decidir, o que a descoberta resolveu, quais verificações eram dispensáveis para o escopo e o que vale repetir ou corrigir. Se a entrega não trouxer aprendizado reutilizável, conclua com o registro do aceite e das evidências.
3. **Atualizar a fonte que orienta o trabalho.** Mantenha evidência e detalhes específicos na entrega. Para um aprendizado reutilizável, atualize a documentação de contexto e o registro de mudanças. Quando houver mudança de rotina, atualize o ponto correspondente do roteiro ou modelo vigente. Registre origem, escopo e estado. Uma orientação explícita do usuário pode estabelecer uma regra declarada. Uma inferência de um único caso fica registrada como evidência ou proposta até validação.
4. **Revisar e versionar.** Faça a atualização em branch própria, com diff restrito ao aprendizado. Submeta pelo fluxo de revisão do projeto. O BI-12953 ilustra como o critério confirmado de escopo vira orientação para futuras pausas de agendamento. Veja [Alteração de carga](alteracao-de-carga.md).

### Futuro catálogo no GitHub

O repositório GitHub previsto será um catálogo de todas as demandas entregues com sucesso. A entrada de cada demanda deverá permitir localizar o resultado aceito, as evidências e os aprendizados. Use REQ/Jira como identificador e registre data do aceite, resumo da entrega, referências ao RD020 e ao PR, verificações realizadas, pendências e link para eventual alteração na documentação do ILIA.

Até a disponibilização do GitHub, mantenha o fechamento no local de entrega definido para a demanda e o aprendizado reutilizável no contexto da TKE. Antes de publicar no catálogo, confirme repositório, visibilidade, permissões e quais referências ou artefatos podem ser compartilhados. Use apenas o material autorizado, sem credenciais ou dados sensíveis. O desenvolvimento do cliente continua no Azure Repos e o catálogo aponta para suas entregas.
