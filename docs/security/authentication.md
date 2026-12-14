# Autenticação assistida antes de acessar recursos

Procedimento transversal. Leia SECURITY.md na raiz antes de autenticação ou uso de credenciais.

## Ordem de atendimento

1. Entender a operação e identificar serviço, ambiente e tenant/subscription pretendidos a partir da demanda e de configuração não secreta. Informações ausentes que determinem a identidade devem ser confirmadas com o usuário; não inventar defaults.
2. Checar se Azure CLI está instalado. Para operação Azure delegada, executar `python scripts/security/azure_auth_preflight.py --service azure`, acrescentando `--expected-tenant-id` e `--expected-subscription-id` quando esses IDs forem conhecidos. Usar o caminho absoluto da fonte/script instalado na chamada real. Não pedir autenticação para tarefas apenas documentais.
3. Interpretar status: cli_missing exige instalação oficial; login_required exige login; interactive_authentication_required exige renovação/MFA; context_mismatch exige confirmar/corrigir o contexto; cli_context_unavailable pode ser permissão local ou configuração, não presumir falta de login. Um preflight autenticado ainda retorna resource_access=not_tested.
4. Conferir com a pessoa a identidade e o escopo caso ainda não estejam definidos/autorizados na sessão. Antes de usar Azure CLI em tarefa cloud, não basta haver qualquer usuário autenticado.
5. Após sessão válida, somente uma consulta mínima de metadados permitida pode comprovar acesso ao alvo da demanda. Falha 403 não se resolve em loop de login; esclarecer permissões e responsável. Nenhum refresh/carga/compute é disparado como preflight.

## Azure DevOps da TKE

1. Identifique organização, projeto e alvo em `clients/tke/environment/adf-devops.json`. Selecione a conta externa da TKE pela assinatura `devops_subscription_id` e confira `devops_tenant_id`. A conta ilegra usada para os recursos Azure da TKE tem um contexto distinto.
2. Consulte `az account show --subscription <DEVOPS_SUBSCRIPTION_ID>`, projetando apenas usuário, tenant e assinatura. Compare os três com a configuração e a identidade esperada para a tarefa. Se a identidade estiver indefinida, confirme com a pessoa antes da consulta.
3. Obtenha em memória a credencial para a audiência do Azure DevOps com a assinatura explícita, confira o tenant retornado e use essa mesma credencial na chamada HTTPS de leitura ao Repos ou à Wiki. Registre somente os metadados da identidade e o resultado da consulta. Mantenha a conta padrão do Azure CLI e siga a política de login assistido.
4. Ao receber HTTP 403 de outro caminho, inclusive de `az rest --subscription`, confirme a identidade, o tenant e a assinatura usados na chamada e repita uma consulta mínima ao mesmo alvo com a credencial da identidade confirmada. Se a identidade efetiva estiver incerta, registre “acesso inconclusivo”. Se a chamada com a identidade confirmada ainda retornar 403, registre a recusa para aquela conta e aquele alvo, com o código do serviço quando disponível. Se retornar 200, registre acesso de leitura confirmado.

## Orientação didática para login

Explique: “Você precisa entrar com sua própria conta no tenant desta demanda. Não me envie sua senha ou código MFA. Abra um terminal local e execute os comandos abaixo; o login acontece no navegador.”

```powershell
az version
az login --tenant <TENANT_ID>
```


```powershell
az account show --query '{usuario:user.name,tenant:tenantId,subscription:id}' --output table
```

Depois, o agente refaz o helper de preflight para a audience do serviço. Não executar az account set por conta própria: se for necessário trocar a subscription, indicar a mudança concreta para o escopo já autorizado. Azure CLI, Databricks CLI  têm identidades/permissões distintas; não reutilizar implicitamente contas encerradas.

## Evidência disponível

Os testes locais usam respostas simuladas e credenciais sintéticas para verificar os estados de autenticação, supressão de valores e endpoints fixos. Não demonstram login real, autorização cloud ou homologação visual do diálogo em cada estação. Ao executar pela primeira vez, validar a abertura do campo local e permitir cancelamento; se indisponível, não usar chat como fallback. Os scripts não foram usados com credenciais reais para desenvolver este controle.
