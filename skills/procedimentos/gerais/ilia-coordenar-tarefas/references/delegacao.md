# Delegação e controle de posse
+
+Para tarefa curta, o coordenador pode manter um registro compacto na sessão. Para trabalho sustentado/retomável, registrar no handoff da entrega, sem criar um sistema de agendamento novo:
+
+| Campo | Informação |
+|---|---|
+| tarefa/agente | Identificação da tarefa e papel responsável |
+| objetivo e aceite | Resultado esperado e como verificar |
+| entradas | Paths, revisão/commit, contrato e fontes obrigatórias |
+| depende de | Tarefas/decisões que precisam terminar primeiro |
+| escrita exclusiva | Repo/worktree e arquivos exatos atribuídos |
+| recursos compartilhados | Recurso/ambiente, operação permitida e acordo de janela/uso |
+| estado | planejado, executando, aguardando, concluído, cancelado |
+| próximo passo | Saída esperada, critério de parada e transferência |
+
+Antes de delegar, conferir se dois escritores ou operações remotas disputam o mesmo alvo. Se disputa existir, serializar ou atribuir integrador único. A reserva de recurso compartilhado exige acordo com os responsáveis; um registro local não impede usuários externos de usar o cluster. Sem isolamento/acordo suficiente, não executar a etapa remota dependente.
+
+Ao concluir, integrar as mudanças/evidências, liberar a atribuição e preservar o que precisa de retomada. Se o agente falhar, for cancelado ou ficar sem condição de prosseguir, registrar arquivos/resultados parciais, impedir outro escritor até conferir o estado e transferir explicitamente a posse. Cancelar agente não autoriza apagar seus arquivos, descartar trabalho ou desligar um cluster compartilhado.
+
+Subagentes recebem contexto mínimo suficiente, não apenas um título: cliente/critério/versão quando pertinentes, segurança, fontes e limites devem acompanhar a tarefa. Retorno curto com artefatos e evidências evita copiar logs inteiros. Nunca incluir valores secretos no registro ou no pacote de delegação.
+