# Roteiro integral de transferência, desenvolvimento, validação e publicação

## Fase 0 — Preparar o computador e o projeto
1. Instalar Antigravity (IDE ou extensão) conforme instruções oficiais, Kotlin/JDK 17, Python >=3.11, Git, Android Studio/SDK Android 36, Android Platform Tools e um emulador. Verificar permissões de KVM/ADB.
2. Extrair este ZIP em uma pasta **não versionada** como `~/Projetos/portal-revisao-v23`.
3. Abrir a **raiz da pasta extraída** no Antigravity (`File > Open Folder` ou equivalente). O agente verá `AGENTS.md`, `projeto/android`, `projeto/backend`, `projeto/contracts`, `projeto/tests` e `docs`.
4. Configurar permissões do agente como **Request Review** / **Ask** para operações sensíveis. Evitar modo Turbo, execução irrestrita e permissão geral fora do workspace.
5. Confirmar que o Antigravity mencionou `AGENTS.md` e leu os dois primeiros documentos, sem enviar credenciais. Se não mencionar, pedir explicitamente para abrir e resumir esses arquivos.
6. Rodar `python3 scripts/auditar_publicacao.py projeto` e `bash scripts/testar_base.sh`; guardar saída como evidência.
7. Rodar `bash scripts/diagnostico.sh` para checar Android; se faltar SDK/Gradle, instalar componentes pelo Android Studio antes de afirmar que há APK.

## Fase 1 — Auditoria e estabilização do backend (P1)
8. **Primeiro corrigir** os itens P1 de `02-AUDITORIA_SEGURANCA.md`: limitar chamadas por identidade e IP, introduzir fila durável com lease/heartbeat/retries limitados, garantir idempotência de Gemini em concorrência e recuperar créditos reservados após falhas.
9. Separar ambiente `test`, `homologation` e `production`; padronizar logs por request_id sem dados privados, timeouts, backoff e saneamento de exceções.
10. Implantar métricas de erro e cotas; aplicar limites de gasto e bloqueio automático de chamadas Gemini. Não testar com tokens pagos sem autorização.
11. Testar com PostgreSQL real isolado (Docker ou serviço local) em vez de apenas SQLite; verificar transação de compras, idempotência, timeouts e 10/100 requisições concorrentes.

## Fase 2 — Domínio e contratos
12. Corrigir validação de 66 livros e limites reais de capítulo/versículo, validação editorial pt-BR e moderação de conteúdo. Não usar blacklist de palavras como única validação.
13. Gerar/revisar `contracts/openapi.yaml` como fonte de verdade. Sincronizar modelos Pydantic, Kotlin serializável, endpoints, status e tratamento de erros.
14. Criar testes de contrato que falhem em mudanças incompatíveis; adicionar testes de idempotência, transições de pagamento e diário gratuito.
15. Separar DTO, domínio, persistência e gateway. Alinhar estado de checkout e código do erro de saldo insuficiente.

## Fase 3 — Persistência e dados pessoais
16. Revisar migrações Room/Alembic, FK e índice; melhorar autosalvamento para serializar edições e preservar rascunhos após falha ou troca de tela.
17. Corrigir importação das letras para **streaming limitado a 5 MB** antes de alocar todo o conteúdo e garantir atomicidade na gravação.
18. Testar criação, restauração, exportação, exclusão lógica e histórico das notas, inclusive rotação de tela e morte de processo.
19. Usar apenas acervo de direitos conferidos; títulos/índices e letras devem ser tratados separadamente. A fonte bíblica completa precisa de licença verificável.

## Fase 4 — Integrações externas em sandbox
20. Registrar somente **identificadores não secretos** e variáveis de configuração locais; colocar chave Gemini e SumUp em gerenciador de segredos/ambiente, nunca no APK nem no Git.
21. Verificar modelo Gemini atualmente válido, cota gratuita, limites, saída JSON e fallback editorial. Exigir pt-BR.
22. Implementar SumUp em **sandbox**, verificar merchant, preço, moeda, status e referência diretamente no provedor; testar repetição de pedido, perda de resposta, reembolso e pagamento pendente. Não habilitar `sumup_live`.
23. Definir se haverá distribuição fora da Play ou adesão ao programa aplicável antes de oferecer pagamento externo no Android.

## Fase 5 — Android nativo e E2E reais
24. Executar `bash scripts/preparar_gradle.sh` (se o wrapper ainda faltar), `bash scripts/compilar_android.sh`, corrigir erros sem mascarar falhas.
25. Criar emulador Android com Play Services e testar login OAuth em projeto de homologação. Rodar `bash scripts/testar_instrumentados.sh`.
26. Exercitar as seis telas, 320–840dp, orientação, TalkBack, tema, leitura contínua, favoritos e anotações sem rede.
27. Testar caminho completo App → backend PostgreSQL → Gemini sandbox → resultado e débito único; App → SumUp sandbox → confirmação no servidor → créditos. Capturar `adb` screenshots **do APK**, separando-os dos previews HTML.
28. Confirmar 100% pt-BR e proteção de anotações; inspecionar tráfego HTTP e backup do Android.

## Fase 6 — GitHub com revisão final
29. Seguir `03-PLANO_GITHUB.md`: branch documentada → backend → domínio → persistência → contratos → integrações → Android. Um arquivo/melhoria por commit, até 100 caracteres.
30. Rodar scanner de publicação, testes, `git diff --check`, análise de dependências, verificações de copyright e escopo de arquivos **antes de git add**.
31. Abrir PRs **draft** empilhados, não publicar previews, dados reservados ou credenciais; não fazer merge na `main`.
32. Só depois da validação final: revisar PR por PR, conferir CI, retarget e merge sequencial; realizar release Android em etapa separada e com assinatura protegida.

## Critérios de bloqueio
- Qualquer segredo/certificado/arquivo reservado no diff.
- Teste falhando, cobertura crítica sem teste ou alteração de contrato não sincronizada.
- Cobrança real ou chamada Gemini sem limite de custo.
- Android não compilado e não executado em emulador.
- Fonte bíblica ou letra sem licença de publicação.
- Cliente podendo determinar preço, saldo ou liberação de créditos.
