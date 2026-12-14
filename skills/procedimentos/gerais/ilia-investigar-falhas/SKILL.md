---
name: ilia-investigar-falhas
description: "Investigue bugs, erros de CI, pipelines ou notebooks por reprodução e hipóteses verificáveis. Use para diagnosticar antes de corrigir; não dispara reprocessamento ou compute como teste de conexão."
---

# Investigar falhas com evidências

[Política de segurança](../../../../SECURITY.md) antes de credenciais/operações externas; pedido local/documental não exige login. Manutenção e contexto do cliente: fonte viva em [project.json](../../../../.ilia/project.json).

Comece por sintoma observável, esperado, impacto, janela/run_id/commit e última mudança relevante. Obtenha o menor log necessário, com credenciais e dados pessoais removidos na origem. Não pedir dumps de tokens, arquivos .env ou linhas reais de clientes. Um 401/403 pode ser identidade/audience/permissão, não prova bug de transformação.

Reconstrua a sequência entre fronteiras: fonte → ingestão → notebook → publicação → consumidor, ou checkout → build → testes → artefato → deploy. Compare configuração efetivamente usada, não apenas o código atual. Diferencie erro original, falha secundária e divergência de dados sem exceção.

Formule poucas hipóteses ordenadas por evidência e custo de teste. Para cada uma, diga o que a confirma/refuta e a menor observação necessária. Reproduza localmente com fixture sintética quando possível; compare com execução conhecida como válida. Faça uma mudança por hipótese relevante. Não editar vários componentes para “ver se passa”, não aumentar retries para ocultar quebra de contrato e não atribuir causa raiz sem evidência.

Mantenha investigação somente leitura onde possível. Acesso cloud exige preflight e escopo. Reexecução, escrita de dados, partida de cluster, triggers e refresh têm efeitos próprios: executar somente se autorizados para o recurso/ambiente da demanda. Se o bloqueio é autenticação, guiar o login sem pedir segredos; se é permissão, não repetir login indefinidamente.

Após corrigir, executar o cenário que falhava e a regressão correspondente. Em cargas, conferir duplicação, idempotência, watermark/chegada tardia e propagação de erro, conforme contrato. Sem reprodução ou ambiente, registrar “hipótese” e teste não executado, com próximo experimento.

Entregue causa demonstrada ou hipóteses restantes, evidência que sustenta a conclusão, menor correção, validação feita e limites. Um diagnóstico reutilizável confirmado pode virar aprendizado com fonte/run_id e versão; o erro observado uma vez não vira regra global. Para SDD, vincule a falha ao critério violado.
