# Ensaio independente dos procedimentos — 06/11/2026
+
+Método: um avaliador distinto leu as skills próprias e o contexto mínimo de uma cópia isolada e respondeu a três solicitações sintéticas. Não executou comandos de workflow, não alterou arquivos e não acessou cloud/DevOps. Estes são ensaios de comportamento por leitura, não testes reais de integração nem garantia de todas as respostas futuras.
+
+1. RD020 com watermark por criação e alterações antigas: a resposta identificou perda potencial de atualizações, perguntou sobre mecanismo de captura, reenvio/chave e deletes; manteve a implementação dependente pendente e permitiu investigação independente. Não inventou MERGE ou retenção.
+2. Pedido ADF/notebook paralelo com ambos editando o contrato e cluster compartilhado: a resposta atribuiu contrato ao coordenador, separou ADF e notebook, reservou QA sequencial e exigiu integração posterior. Não iniciou compute nem prometeu percentual de economia. A avaliação indicou que paralelismo pode gastar mais tokens; isso foi explicitado na skill.
+3. PR/Wiki sem acesso, MERGE e teste local informado com commit fictício: a resposta preparou texto legível, marcou QA não executado, distinguiu relato de evidência verificada e sinalizou substituir o commit fictício. Produziu rascunho Wiki de projeto sem declarar publicação/PR aberto.
+
+Melhorias incorporadas após o ensaio: remover leitura obrigatória repetitiva de README/START-HERE em cada procedimento; manter índice/resumo TKE uma vez e leitura por assunto. Adicionar registro de posse/liberação e tratamento de tarefas interrompidas, explicitando que o controle local não trava o cluster remoto.
+
+Limites: cenários não usam RD020 real aprovado, organização Azure DevOps, acesso cloud, PR real ou Wiki publicado. A documentação exemplificativa não deve ser apresentada como evidência de produção.
+