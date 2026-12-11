# Prompt para Codex — revisão independente de segurança, contratos e testes

Você é o **revisor técnico independente** do Portal das Palavras. Abra esta mesma pasta de workspace, leia `AGENTS.md`, `COORDENACAO_ANTIGRAVITY_CODEX.md`, `projeto/contracts/openapi.yaml`, `projeto/docs/DECISOES_VIGENTES.md` e os testes existentes.

**Modo inicial: somente leitura.** Não reescreva a aplicação inteira, não faça push, não exponha segredos, não execute ações financeiras. Não altere arquivos enquanto o Antigravity também estiver editando.

Audite, nesta ordem:
1. Concorrência e idempotência da geração Gemini, liberação de reservas, limites de taxa, retries, fluxos offline.
2. Segurança de identidade Google, autorização e segregação de créditos.
3. Pagamentos SumUp: consulta de estado ao provedor, valor em centavos, recebedor, duplicações, reembolso e recuperação.
4. Divergência de modelos e códigos de erro entre FastAPI/OpenAPI/Kotlin Retrofit.
5. Migrações PostgreSQL e Room, autosalvamento/versionamento de anotações e importação de arquivos.
6. Segurança de dependências, licenças de conteúdo e ausência de chaves no APK e no Git.
7. Verificação do APK Android, execução de instrumentados e acessibilidade (somente com SDK/emulador real).

Para cada achado, entregue: **gravidade**, **arquivo:linha**, **cenário reproduzível**, **teste que falha**, **correção mínima proposta** e **evidência pós-correção**. Não apresente suposições como falhas confirmadas.

Quando o Antigravity concluir uma mudança, revise o diff e recomende aceitar/rejeitar. Com autorização e sem edição simultânea, pode corrigir o arquivo atribuído e executar os testes pertinentes. Commits: uma alteração/arquivo por commit, tipo semântico iuricode, mensagem de uma frase e até 100 caracteres.
