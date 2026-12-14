---
name: ilia-testar-por-risco
description: "Escolha testes e TDD conforme comportamento, contrato e risco, como complemento a SDD. Use em implementação/correção para definir evidência suficiente sem testes artificiais ou repetição sem motivo."
---

# Escolher testes por risco e contrato

[Política de segurança](../../../../SECURITY.md) antes de credenciais/operações externas; pedido local/documental não exige login. Manutenção e contexto do cliente: fonte viva em [project.json](../../../../.ilia/project.json).

Parta dos critérios da especificação e do efeito da mudança. Para regra determinística, parser, contrato ou bug reproduzível, prefira um teste que falha pelo motivo esperado antes da correção, implemente o mínimo que o faça passar e refatore mantendo o comportamento. Um teste que só repete a implementação não demonstra o requisito.

TDD é útil quando há um comportamento testável e ambiente viável. Não exigir ciclo artificial para ajuste só documental, formatação reversível ou comportamento que só existe num serviço sem fixture apropriada. Nesse caso, escolher inspeção, validação estrutural, teste de contrato ou experimento QA delimitado, explicando o alcance. Fixtures sintéticas não comprovam integração real.

Dados: conforme a mudança, cobrir chaves e nulos, duplicatas, chegada tardia, watermark, reprocessamento do mesmo lote, quebra de contrato, preservação de resultado válido e leitura do consumidor. CI/CD: distinguir sintaxe/configuração, testes executados pelo job e resultado no commit correto. Evitar deploy, carga ou refresh como teste de conexão.

Execute a menor seleção relevante primeiro. Ampliar testes quando um contrato compartilhado ou consumidor afetado justificar; repetir somente após mudança, falha ou dúvida concreta. Registrar comando/ambiente/commit, resultado e limitações sem credenciais. Sem acesso a QA, dizer not_run/blocked e manter evidência local separada.

Não declarar sucesso antes de observar conclusão; aceitação assíncrona exige acompanhamento no escopo autorizado. Use o procedimento de validação para consolidar critérios/evidências e revisão quando cabível. Não apagar um teste válido apenas para deixar a execução verde.
