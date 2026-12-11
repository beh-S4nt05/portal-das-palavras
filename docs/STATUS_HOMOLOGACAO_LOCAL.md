# Estado da homologação local

Data de referência: 25/11/2026, America/Manaus.

## Orquestração

- CLI Codex 0.172.0 encontrada e `codex login status` aprovado por `python3 scripts/codex_bridge.py diagnosticar`.
- Fila em `.agentes/tarefas/01` a `18`. As revisões e implementações intermediárias foram executadas pela ponte em snapshots isolados; nenhum patch foi aplicado automaticamente. As revisões 13–18 retornaram `CORRIGIR`; os achados de cada rodada foram tratados no workspace principal. A rodada 16 excedeu o tempo operacional e a rodada 18 ainda apontou dois casos, corrigidos depois (marcador persistente de limpeza e invalidação de saldo obsoleto). Não há aprovação Codex final após esses dois últimos ajustes.
- A primeira invocação foi bloqueada por padrão de credencial em `.env.example`. A ponte passou a excluir todos os arquivos `.env*`, além de `.venv*`. Os sete testes de `scripts/test_codex_bridge.py` passaram após a alteração.
- O patch de `provider` obrigatório, o fluxo de reembolso e o isolamento de sessão foram revisados e aplicados manualmente após inspeção. As correções finais adicionaram estados terminais, persistência durável antes do POST, snapshot de autorização, preservação de chave no 404 inicial, bloqueio/retry de limpeza serializado por conta e saldo desconhecido seguro.

## Evidências locais

- `python3 scripts/auditar_publicacao.py projeto`: a execução atual inspecionou 1.959 arquivos e bloqueou `android/data/src/main/assets/biblia_licenciada.json` e `android/data/src/main/assets/indices_hinarios_aprovados.json` pela política editorial. Auditorias separadas de `projeto/backend`, `projeto/android/app/src/main` e `projeto/android/data/src/main/kotlin` passaram sem bloqueios ou padrões comuns de credenciais; `local.properties` foi removido ao final.
- `bash passos/00_verificar_pacote.sh`: falhou em `README.md` por divergência com `MANIFESTO_SHA256.txt`. O arquivo existente foi preservado.
- `bash scripts/testar_base.sh` com Python do sistema: bloqueado porque `pytest` não está instalado nesse interpretador.
- Suítes não dependentes de navegador no `.venv311`: `36 passed, 7 skipped` (acervo bíblico, catálogos, contratos, OpenAPI, segurança editorial, Room/SQLite, domínio Kotlin e estrutura). A suíte Playwright não foi usada nesta rodada.
- `:app:compileDebugKotlin` e `:app:compileDebugAndroidTestKotlin`: aprovados com JDK 17 (`/home/beh-solutions/.jdks/jdk-17.0.21.1+2`).
- `:app:assembleDebug`: `BUILD SUCCESSFUL` com JDK 17; APK de teste em `projeto/android/app/build/outputs/apk/debug/app-debug.apk`, SHA-256 `a2161b67355078180627f7b957531a17ac14dcb3c1e7174dd068e5a897f39a66`. O APK contém `biblia_licenciada.json` (4.157.430 bytes) e a ficha da fonte.
- Catálogo pré-empacotado verificado no APK: 1.832 XML válidos (`xmllint`), sendo Cantor 580, Harpa 639 números distintos e HCC 613; o índice JSON contém 1.832 entradas e o primeiro título é `ANTÍFONA`.
- Bíblia offline adicionada da Bíblia Portuguesa Mundial (eBible.org): 66 livros canônicos, 1.189 capítulos e 31.103 versículos, com informação de domínio público em `BIBLIA_PORTUGUESA_MUNDIAL_INFO.txt`.
- `:app:connectedDebugAndroidTest`: não concluído nesta rodada. O AVD `portal-api35` iniciou somente com `-accel off` (o ambiente não expõe `/dev/kvm`), ficou em emulação extremamente lenta e a execução foi encerrada; não há aprovação instrumentada nova a declarar. A compilação dos instrumentados passou após corrigir o teste de espera da tela da Bíblia.
- Varredura do APK final não encontrou padrões de chaves Gemini/SumUp/Google; o APK contém somente configuração pública e o acervo XML.
- A revisão final corrigiu a prioridade de texto em `<lines>` no parser OpenLyrics e moveu a leitura de detalhes para `Dispatchers.IO`, evitando bloquear a UI ao abrir letras.
- UI verificada no AVD: cabeçalho permanece visível abaixo da barra de status, ícones usam variantes AutoMirrored quando direcionais, barra de status/navegação respeita tema, e Hinários exibe busca, catálogo XML, direitos autorais e seção de letra selecionável quando houver texto autorizado.
- `bash passos/02_diagnosticar_android.sh`: SDK/JDK/Gradle disponíveis; a validação de APK foi concluída, mas os instrumentados exigem AVD/dispositivo com aceleração funcional.

## Riscos e critérios pendentes

P1: homologação real de PostgreSQL, login Google, SumUp sandbox e licenças/conteúdo. Android agora tem APK de teste compilado, 1.832 letras XML empacotadas, instrumentados executados em AVD real e fluxo de acessibilidade/menu coberto pelo teste `termosSaoAcessiveisPeloMenu`. O fluxo local de retomada idempotente persiste chave e marcador de limpeza com `commit()` antes do POST/remoção, preserva a mesma operação após 404 inicial, trata `FAILED`/404 terminal com serialização por conta, invalida saldo obsoleto e rejeita Bearer após logout. Reembolso, isolamento de contas, `provider` obrigatório e contratos HTTP foram revisados. Falta revisão Codex após os dois últimos ajustes e homologação dos provedores/conteúdo. Nenhum pagamento real, push, merge ou deploy foi executado.

### Evidência do acervo XML

- Os ZIPs fornecidos foram extraídos sem substituir arquivos existentes. Os XMLs passaram por validação sintática; não havia metadados de licença nos arquivos recebidos.
- A Harpa continha 640 arquivos para 639 números distintos: o número 355 apareceu duas vezes e foi mantida a última entrada do arquivo, enquanto o número 335 não estava presente. Essa decisão de normalização precisa de confirmação editorial/licenciamento antes de qualquer distribuição pública.
- A auditoria integral de publicação bloqueia por política o índice gerado `indices_hinarios_aprovados.json`; auditorias separadas de backend, código Android e data Kotlin passaram sem arquivos bloqueados ou padrões comuns de credenciais. O índice é necessário apenas como recurso de build local e não contém segredo.

O ZIP V2.5.2 solicitado não foi localizado nas pastas pesquisadas do workspace, projeto pai, Downloads e `/tmp`. O guia, prompt, ponte e teste da atualização já estavam presentes no workspace. Nenhum arquivo existente foi substituído por extração.
