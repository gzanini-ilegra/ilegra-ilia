---
name: ilia-validar-entrega
description: "Valide o que foi implementado contra critérios e evidências, incluindo revisão de código e resposta a feedback. Use antes de declarar uma entrega concluída; revisão independente exige outro avaliador real."
---

# Validar critérios e revisar mudanças

[Política de segurança](../../../../SECURITY.md) antes de credenciais/operações externas; pedido local/documental não exige login. Manutenção e contexto do cliente: fonte viva em [project.json](../../../../.ilia/project.json).

Leia objetivo, especificação/versão, critérios, diff real e evidências disponíveis. Monte o mínimo critério → teste/inspeção → resultado que permita julgar a mudança. Escolha testes pelo risco, não pelo número de arquivos ou por um checklist universal. Verificação local, integração QA e aceite de negócio têm escopos diferentes.

Antes de declarar sucesso, verifique o resultado efetivo dos comandos/execuções relevantes. Registre passed, failed, not_run ou blocked. Se mudou o código após um teste, avalie quais evidências precisam ser renovadas; não apresentar resultados anteriores como prova da revisão atual. Não repetir suítes custosas sem mudança, falha ou preocupação específica que justifique.

Em review, priorize defeitos de correção, segurança, contrato, concorrência, regressão e ausência de evidência material. Cada achado deve ter localização precisa, condição de ocorrência, consequência e correção sugerida ou teste que faltou. Preferências cosméticas não viram bloqueios. Quando não houver achados, diga o escopo revisado e os limites; isso não garante ausência de bugs.

Se atuar como revisor, não alterar os arquivos do implementador durante a avaliação. Autoverificação é útil, mas não deve ser anunciada como revisão independente. Solicite revisão externa quando o impacto e a tarefa justificarem, com contexto mínimo suficiente, diff/commit e critérios, sem direcionar o resultado desejado.

Ao receber comentários, confirmar o comportamento citado com evidência. Corrigir os procedentes, explicar discordância técnica de forma objetiva e pedir esclarecimento apenas quando necessário. Não aceitar mecanicamente toda sugestão nem defender a implementação por apego. Após a correção, executar a verificação afetada e atualizar PR/Wiki quando o comportamento mudou.

Para dados, verificar conforme contrato: schema, chaves/nulos/duplicatas, contagens, regras, idempotência, limites QA/Prod e leitura do consumidor. Para CI, distinguir YAML válido de pipeline efetivamente executada. Para BI, incluir fórmula/RLS/consumidores afetados quando aplicável. Evidência operacional real só existe após execução autorizada e conclusão observada.

Termine com critérios cobertos, achados priorizados, resultados e pendências. “Pronto para revisão humana” não é merge, CAB, publicação ou validação de negócio.
