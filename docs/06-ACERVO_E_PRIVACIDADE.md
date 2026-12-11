# Acervos e privacidade — separação obrigatória

No GitHub público e em pacote enviado a assistentes não incluir:
- letras de terceiros sem licença, mesmo que disponíveis gratuitamente em outros aplicativos;
- índices comunitários cuja licença de redistribuição não esteja clara;
- texto bíblico integral não autorizado;
- anotações, backups, arquivos pessoais, logs sensíveis;
- dados bancários, tokens, chaves Gemini, segredos SumUp, certificados de assinatura Android.

As estruturas de banco, validadores, interfaces e **índices que tenham licença verificada** podem ser versionados em suas próprias fases. A ausência de índices neste pacote de transferência faz alguns testes pularem e deixa o catálogo sem conteúdo: não mascarar isso com dados inventados.

Caso precise auditar conteúdo privado, mantenha-o em pasta **fora do workspace do Antigravity** e fora do clone Git; use manifesto público com IDs, título, direitos e status. Só apresente conteúdo ao agente depois de verificar a permissão e a finalidade.

A prévia HTML V2.2 continua em arquivo externo para inspeção de UX; não deve ser usada como base de produção ou anexada a um PR.
