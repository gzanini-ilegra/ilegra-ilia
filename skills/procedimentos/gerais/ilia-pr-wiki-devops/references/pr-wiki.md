# PR claro e documentação de pipeline

## PR proporcional à mudança

Usar o template existente. Se não houver, começar pelo problema e resultado; exemplo sintético:

**Título:** Corrige duplicação ao reprocessar o mesmo lote de vendas

**Descrição:** Ao repetir um lote já processado, a carga inseria as mesmas linhas novamente. A alteração aplica a chave de negócio definida no RD020 durante a gravação e mantém o resultado estável na reexecução.

**Validação:** preencher apenas os testes efetivamente executados e o commit/ambiente correspondente. Se QA não ocorreu, registrar isso e o cenário ainda necessário. Não copiar a frase de exemplo como evidência real.

**Impacto e retorno:** indicar consumidores afetados, reprocessamento necessário e rollback possível, se material. Retenção/histórico não devem ser alterados implicitamente pela correção. Vincular REQ/RD020/chamado e página/draft Wiki aplicável.

PR pequeno pode ter dois parágrafos e validação. Mudança complexa pode precisar de contratos/diagramas referenciados; evitar colar todo o plano técnico no corpo. Leitor deve entender por que mudar, o que muda e como foi verificado.

## Página Wiki de pipeline

Adaptar ao tipo real (ADF ou CI/CD) e à convenção da equipe:

| Informação | Conteúdo útil |
|---|---|
| Propósito | Resultado e necessidade de negócio; referência da demanda |
| Identificação | Repo, caminho de código, pipeline, ambiente, dono conhecido ou pendente |
| Fluxo | Fonte, etapas e destinos; diagrama pequeno se ajudar |
| Contrato | Schema/chaves/granularidade, parâmetros e dependências sem valores secretos |
| Execução | Trigger, frequência/timezone e ordem, quando definidos |
| Carga | Inicial/incremental, watermark, histórico, chegada tardia e deduplicação aprovados |
| Qualidade | Regras/limites, falha, reconciliação e consumidores |
| Operação | Logs/run_id, sinais de erro, reexecução segura e pré-requisitos |
| Entrega | Commit/PR, evidências, limitações de QA e rollback aplicável |
| Atualização | O que mudou, fonte da decisão e revisão do conteúdo |

Não incluir credenciais, tokens, connection strings sensíveis, dumps de dados pessoais ou IDs inventados. Documentar referências ao cofre, não o valor. Distinguir rascunho local, documento incluído no PR e página efetivamente publicada. Se a plataforma hospeda Wiki de projeto separado do Git de produto, registrar os dois destinos e não declarar atomicidade entre eles.

## Interfaces oficiais

- [Azure Repos PR CLI](https://learn.microsoft.com/en-us/cli/azure/repos/pr): criação/inspeção; manter auto-complete e bypass desativados.
- [Wiki de projeto](https://learn.microsoft.com/en-us/azure/devops/project/wiki/wiki-create-repo): repo Wiki próprio, paths e versões.
- [Wiki publicado de código](https://learn.microsoft.com/en-us/azure/devops/project/wiki/publish-repo-to-wiki): publicação de Markdown do repo/branch selecionados.

Conferir documentação atual e ferramenta disponível antes de emitir comandos. Esta referência não autentica nem autoriza publicação externa.
