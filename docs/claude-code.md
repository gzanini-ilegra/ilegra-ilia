# ILIA no Claude Code

Guia para instalar, usar e manter o ILIA no Claude Code. Para o Codex, veja [instalação e atualização](plugin-ilia.md). As notas de tradução de termos entre os dois programas estão em [ILIA no Claude Code (mapeamento de ferramentas)](../skills/coordenacao/ilia/references/claude-code-tools.md).

## Em uma frase

O ILIA é um plugin. Você edita **uma pasta só** (a fonte); o build gera uma cópia pronta em `dist/ilia`; o Claude Code instala essa cópia. A atualização automática repete esse caminho sozinha sempre que você muda um arquivo da fonte.

## Como as peças se encaixam

Pense numa loja de aplicativos em duas camadas: a **prateleira** (marketplace) diz que o plugin existe e onde está; o **produto** (plugin) é o que de fato fica instalado.

| Peça | O que é | Posso editar? |
|---|---|---|
| Pasta ILIA (fonte) | O projeto de verdade: habilidades, contexto TKE, scripts, documentação | **Sim**, é o único lugar para editar |
| `dist/ilia` | Cópia gerada pelo build a partir da fonte | Não: é apagada e refeita a cada build |
| Cópia instalada no Claude Code | O que o Claude Code carrega nas conversas | Não: é substituída a cada atualização |
| Marketplace `ilia-local` | A prateleira local, definida em `.claude-plugin/marketplace.json`, que aponta para `dist/ilia` | Só pelo projeto |

## Instalar (uma vez)

Na pasta ILIA:

```powershell
python scripts/install_ilia.py --host claude
```

Use `--host all` para instalar no Claude Code e no Codex de uma vez. O instalador valida a fonte e a documentação, roda os testes, gera `dist/ilia`, cadastra a prateleira `ilia-local` e instala `ilia@ilia-local`. Ele só mexe nesse plugin.

Depois, abra uma **conversa nova** no Claude Code. Conversas já abertas mantêm as instruções antigas.

## Usar

- Digite `/ilia:ilia` ou escreva "oi, ILIA". Ele responde com uma apresentação curta e as opções de ajuda.
- As demais habilidades seguem o mesmo padrão, por exemplo `/ilia:ilia-refinar-rd020`.
- Os seis papéis de trabalho viram subagentes do plugin, como `ilia:analista-demanda`, e só são acionados quando há ganho real.

## Atualização automática

Depois de ativada, você edita os arquivos da fonte normalmente e o ILIA instalado acompanha.

**O que acontece, passo a passo**

1. Uma tarefa agendada do Windows roda `scripts/auto_refresh.py` a cada 2 minutos, com a janela oculta.
2. Cada execução compara os arquivos da fonte com a última sincronização bem-sucedida. Ficam de fora `dist/`, `.git`, caches e os arquivos que o próprio processo gera (`DOCUMENTACAO.md`, `docs/documentation-state.json` e as evidências de instalação).
3. Se algo mudou, ela espera os arquivos ficarem **60 segundos sem edição**, para não atualizar no meio do seu trabalho.
4. Então regenera a documentação central e roda `install_ilia.py --refresh`, que valida, testa, gera `dist/ilia` e reinstala.
5. O resultado fica no log. A nova versão aparece em conversas novas.

**Ativar**

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\install_auto_refresh.ps1
```

O script faz uma primeira sincronização completa e só então registra a tarefa. Não precisa de administrador. Precisa de Python 3.11 ou mais novo, o mesmo que o build já exige.

**Comandos úteis**

```powershell
python scripts/auto_refresh.py --status    # último resultado e se há mudanças pendentes
python scripts/auto_refresh.py --dry-run   # só diz se haveria atualização
python scripts/auto_refresh.py --force     # atualiza agora, mesmo sem mudanças
powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\install_auto_refresh.ps1 -Status
powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\install_auto_refresh.ps1 -Remove
```

**Onde ficam o log e o estado:** em `%LOCALAPPDATA%\ILIA\auto-refresh\` (`auto-refresh.log` e `state.json`). Ficam fora do projeto de propósito: se ficassem dentro, o próprio log contaria como mudança na fonte.

**Pausar:** o `-Remove` acima só para a atualização automática; o ILIA já instalado continua como está.

## O que a automação não faz

- **Não troca o número da versão.** Para publicar uma versão nova, alinhe a versão em `plugin.json`, `.codex-plugin/plugin.json`, `.claude-plugin/plugin.json` e `.claude-plugin/marketplace.json` antes; o validador exige que sejam iguais.
- **Não descreve habilidades novas.** Uma habilidade nova precisa de entrada em `skills/index.json` e de um resumo no gerador `scripts/update_documentation.py`. Sem isso a atualização falha e o log explica o motivo.
- **Não insiste quando falha.** Se uma etapa falhar (teste, varredura de segurança, documentação), ela registra no log e só tenta de novo depois de uma nova edição, ou com `--force`. Se a falha acontecer durante a reinstalação, rode `python scripts/install_ilia.py --host all --refresh` para restabelecer a instalação.
- **Não mexe em conversas abertas.** Elas guardam as instruções que carregaram; abra uma conversa nova.
- **Só roda com o computador ligado e você logado.**
- **Não roda a partir de `dist/ilia`.** Use sempre a pasta-fonte.

Credenciais e segurança continuam como em [SECURITY.md](../SECURITY.md): a automação não lê nem grava segredos, e a varredura de segurança do build continua bloqueando a atualização se encontrar material suspeito.

## Economia de tokens

O Claude Code reenvia a conversa inteira a cada mensagem, então o que pesa é **o tamanho do contexto** e **por quanto tempo você o carrega**. As medidas abaixo seguem a [página oficial de custos do Claude Code](https://code.claude.com/docs/en/costs).

**O que já vale no Claude Code.** As regras de economia do ILIA ficam em arquivos compartilhados, e o `CLAUDE.md` importa o `AGENTS.md`; por isso elas valem nos dois programas: saudação não carrega contexto (entrada leve), documentos e habilidades entram só quando a demanda precisa, o contexto circula por ponteiros e resumos, e subagentes só entram quando há ganho real. O que é específico do Claude Code:

| Medida | Onde | Efeito |
|---|---|---|
| Instruções de compactação | bloco `# Compact instructions` em [CLAUDE.md](../CLAUDE.md) | Ao compactar, o Claude Code preserva cliente, RD020, critérios, decisões, responsáveis por arquivo, limites de segurança e próximo passo, e descarta logs e dumps |
| Modelo por papel | [.claude-plugin/agent-models.json](../.claude-plugin/agent-models.json) | Analista de demanda, engenheiro de dados, especialista BI e validador usam Sonnet; arquiteto e revisor herdam o modelo da sessão |

Para mudar o modelo de um papel, edite o `agent-models.json` (valores `sonnet`, `opus`, `haiku`, `fable`, um ID completo ou `inherit`; papel ausente usa o modelo da sessão). O build valida os nomes, e a atualização automática aplica a mudança.

**Hábitos que mais economizam**

| Quando | Faça | Por quê |
|---|---|---|
| Trocar de assunto | `/clear` (use `/rename` antes e `/resume` para voltar depois) | O contexto antigo é reenviado a cada mensagem |
| Mesmo assunto, conversa longa | `/compact Foque em decisões, critérios e arquivos alterados` | Resume com foco. O `/compact` lê a conversa inteira, então use antes de ela ficar enorme |
| Saber para onde vão os tokens | `/usage` (consumo da sessão) e `/context` (o que ocupa o contexto) | Medir antes de cortar |
| Trabalho rotineiro | Sonnet, trocando com `/model`; Opus só para decisão de arquitetura ou raciocínio em várias etapas | Sonnet resolve a maior parte e custa menos |
| Tarefa simples | Menos raciocínio com `/effort` | O raciocínio é cobrado como saída |
| Tarefa grande | Modo plano (Shift+Tab); `Esc` ou `/rewind` ao notar o rumo errado | Evita refazer trabalho |
| Ao pedir | Pedido específico ("ajuste a validação do notebook X"), não "melhore tudo" | Menos arquivos lidos |
| Saída volumosa (testes, logs) | Delegar a um subagente | Só o resumo volta para a conversa |

**Onde estão os custos fixos do ILIA** (estimativa de 06/11/2026, cerca de 4 caracteres por token; meça de novo com `python scripts/token_budget.py`):

- **Catálogo das 36 habilidades do plugin principal:** ~3,2 mil tokens em toda conversa com o plugin ativo, segundo `scripts/token_budget.py` em 13/11/2026 (eram ~4,2 mil com 41, antes do plugin opcional). As 9 habilidades Azure auxiliares foram para o plugin opcional `ilia-azure-extras` (~1,3 mil tokens, só se instalado).
- **`AGENTS.md`:** ~2,5 mil tokens, só em conversas abertas na pasta do projeto (medido em 13/11/2026, depois de incluir dados das fontes e escopo de escrita; ~2,6 mil antes da revisão de redação dessa data).
- **Procedimentos ILIA, quando carregados:** o aviso de segurança e o bloco "Localizar a fonte" se repetem em cada um para valer também fora da pasta do projeto; a revisão de 13/11/2026 encurtou esses trechos (~1,7 mil caracteres a menos somados) e a coordenação `ilia` (10,6 → 9,6 mil caracteres).
- **Busca no Jira da plataforma ILIA:** cada consulta abre um `claude -p`. Com `--disable-slash-commands` e `--tools ToolSearch`, o contexto por consulta caiu de ~93 mil para ~51 mil tokens (medido em 09/11/2026, mesma busca, mesmo resultado).
- **Habilidades oficiais grandes, quando carregadas:** `azure-pipelines` ~22 mil, `azure-data-factory` ~16 mil, `azure-databricks` ~15 mil. Carregue só a que a demanda precisa.

Os números são estimativas; `/usage` e `/context` mostram os valores reais.

**O que não dá para cortar daqui**

- **Esconder as descrições das habilidades oficiais que ficam no plugin principal.** O ajuste `skillOverrides` do Claude Code não vale para habilidades de plugin, e editar os arquivos quebraria a verificação de hashes do upstream. O que dá para fazer já foi feito: as raras foram para o plugin opcional. Nas conversas que não forem do ILIA, desative o plugin pelo `/plugin`.
- **Filtrar saída de testes e logs com hooks.** Reduz muito, mas o pacote não usa hooks para isso. Os hooks do pacote servem ao roteamento de habilidades (veja abaixo).

**Idas e voltas evitadas.** Cada bloqueio ou confirmação de hook custa uma rodada de conversa. As travas de Bash deixam passar busca ou mensagem que só cita o texto (`grep "DROP TABLE"`, `rg spark.read`, `git commit -m "..."`, sem pipe nem substituição de comando), e os hooks leem o transcript de forma incremental (cache em `%TEMP%/ilia-hooks`), em vez de relê-lo inteiro a cada chamada.

**Catálogo cortado e roteador de habilidades.** O Claude Code limita o tamanho do catálogo de habilidades que envia ao modelo. Numa sessão de 09/11/2026 com o plugin ativo, as 16 habilidades `azure-*` vieram com descrição e a maioria das `ilia-*` (arquitetura, engenharia, SDD, sprint…) veio só com o nome. Sem descrição, o modelo não liga o assunto à habilidade e segue sem o contexto. O pacote compensa com o roteador `scripts/hooks/skill_router.py`: a cada pedido, ele compara o texto com `capabilities/skill-routing.json` e injeta uma linha curta (cerca de 50 tokens) com as habilidades do assunto ainda não carregadas. Quando o pedido é de desenvolvimento (criar, alterar, corrigir, implementar…, lista em `development` no mesmo arquivo), a linha manda carregar antes de ler código, editar ou rodar comandos, sem a pessoa precisar pedir; em pergunta, ela só sugere. Se o modelo mesmo assim tentar gravar notebook, JSON do ADF, SQL , a trava `require_skills.py` bloqueia até a habilidade ser carregada, inclusive por Bash/PowerShell; para JSON do ADF, vale a curadoria `adf-authoring` ou o índice `azure-data-factory`.

**Menor habilidade que cobre o assunto.** As oficiais `azure-*` (Data Factory, Databricks, Synapse, Blob, DevOps, Repos) são índices de links do Microsoft Learn sobre a plataforma inteira, com 27 a 63 mil caracteres cada. Código PySpark usa só a curadoria `databricks-pyspark-batch` (~1 mil tokens); `azure-databricks` (~15 mil) entra para cluster, runtime, jobs, secrets, rede ou deploy. JSON do Data Factory usa a curadoria `adf-authoring` (~0,9 mil tokens, mais a referência que o artefato pedir), e `azure-data-factory` (~16 mil) fica para IR/SHIR, rede, CI/CD e limites. Views e external tables do Synapse serverless usam `synapse-serverless-sql` (~0,8 mil), e `azure-synapse-analytics` (~14 mil) fica para workspace, rede, pools e CI/CD. Desenho de arquitetura carrega a habilidade de um serviço só para confirmar uma interface ou um limite, e PR/Wiki só a da operação em curso. Para incluir um assunto, acrescente uma regra nesse arquivo; o teste `tests/test_skill_router.py` confere que os nomes existem.

## Se algo não funcionar

| Sintoma | O que fazer |
|---|---|
| `/ilia:ilia` não aparece | Abra uma conversa nova; se persistir, feche e abra o Claude Code. Confira a instalação com `claude plugin list` |
| O log mostra falha de documentação | Rode `python scripts/update_documentation.py --write` e leia a mensagem; geralmente falta o resumo de uma habilidade nova |
| O log diz que `codex` ou `claude` não foi encontrado | A tarefa agendada usa o PATH do seu usuário. Confirme que o comando abre em um terminal comum ou rode com `--host claude` |
| Quero ver o que a tarefa fez | Abra `%LOCALAPPDATA%\ILIA\auto-refresh\auto-refresh.log` |
| Quero parar a atualização automática | Rode o `install_auto_refresh.ps1` com `-Remove` |

## O que ainda precisa ser confirmado

Estes pontos foram escritos e testados com simuladores, mas ainda não comprovados na sua máquina. Confirme na primeira vez e depois apague esta seção:

- O registro da tarefa agendada no Windows e a execução com janela oculta.
- Que o Claude Code passa a mostrar o conteúdo novo quando só os arquivos mudam e a versão continua a mesma. O instalador desinstala e reinstala o plugin, mas o comportamento do cache do Claude Code não foi verificado.
- A atualização conjunta do Codex quando os dois programas estão instalados.
- Que cada papel passa a rodar no modelo definido em `agent-models.json`. O campo `model` dos subagentes é documentado pelo Claude Code, mas o efeito não foi observado na prática.
