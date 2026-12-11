> **Fluxo automático (recomendado):** entregue `PROMPT_ORQUESTRADOR_AUTONOMO.md` ao Antigravity. **Não execute manualmente** os comandos abaixo se o agente tiver acesso ao terminal. Ele próprio deve executá-los, registrar resultados e prosseguir. Para detalhes: `PLANO_EXECUCAO_AUTONOMA.md`.

# Portal das Palavras — execução guiada Antigravity + Codex (V2.5)

**Este arquivo é a entrada única do workspace.** O ZIP foi produzido sem pasta superior: ao extrair dentro de uma **pasta nova e vazia** do Antigravity, `AGENTS.md`, `projeto/`, `scripts/`, `passos/` e `docs/` ficam diretamente na raiz.

## Resultado atual

A base do projeto e a suíte de testes locais foram reunidas da entrega V2.4. As correções de concorrência Gemini, idempotência, limite de uso, validação de referência bíblica e importação de letras estão presentes no código. Isso **não implica** Android compilado, login real, faturamento real, PostgreSQL de produção ou acervo integral de letras.

## Comandos na ordem certa (Linux)

Abra o terminal na raiz da pasta extraída, confira `pwd`, e execute **um comando de cada vez**. Um comando que falhar deve ser corrigido antes de seguir; não use `sudo` para executar o projeto.

```bash
bash passos/00_verificar_pacote.sh
bash passos/01_testes_locais.sh
bash passos/02_diagnosticar_android.sh
bash passos/03_preparar_e_compilar_android.sh
bash passos/04_testar_emulador_android.sh
bash passos/05_auditar_publicacao.sh
```

- `00` valida caminhos, inventário, segredos comuns e integridade dos arquivos-base;
- `01` testa backend, contratos, migrações, regras de negócio e código Kotlin/JVM;
- `02` examina JDK, Android SDK 36, ADB, emulador e Gradle Wrapper; **pode parar aqui** para instalar dependências pelo Android Studio;
- `03` pode **baixar o Gradle** (se ausente) e compila código Android; requer internet/SDK;
- `04` exige **um emulador ou aparelho Android já ligado**; executa instrumentados e capturas reais;
- `05` verifica critérios de segurança, direitos, contratos e arquivos que não devem ir ao GitHub.

### Instalação das ferramentas (quando necessário)

Android Studio → SDK Manager: instalar **Android SDK Platform 36**, Platform-Tools, Build-Tools, Emulator, Command-line Tools e uma imagem de sistema Android compatível. Configurar `ANDROID_HOME` com o caminho do SDK. Recomendado JDK 17+ para o Gradle escolhido; confirmar com `java -version`. O projeto e a versão de plugins exigem conferência de compatibilidade na compilação.

`bash scripts/emulador_android.sh` prepara e inicia o AVD de teste, se a imagem estiver instalada, mas é um processo interativo. Em outro terminal, com emulador ligado, execute a etapa `04`.

## Controle dos agentes

1. Abra **esta pasta raiz** no Antigravity e leia `AGENTS.md` + `COORDENACAO_ANTIGRAVITY_CODEX.md`.
2. Use `PROMPT_ANTIGRAVITY.md` para o agente principal, com permissão de executar comandos de verificação, mas não de publicar, apagar dados ou faturar.
3. Use `PROMPT_CODEX_REVISAO.md` com a **extensão oficial Codex**, se instalada e compatível. Caso não apareça dentro do Antigravity, abra o mesmo workspace no VS Code com Codex ou use Codex CLI; nunca suponha que uma integração não detectada está ativa.
4. Antes de pedir edição ao Codex, pause outras edições sobre o mesmo arquivo; Codex revisa primeiro, Antigravity implementa depois, e o Codex revalida o diff (ou vice-versa).
5. Registre cada bloqueio e evidência em `docs/STATUS_HOMOLOGACAO_LOCAL.md` (arquivo novo, não incluído no Git sem revisão).

## GitHub e limites

Repositório: https://github.com/beh-S4nt05/portal-das-palavras. O PR #1 de documentação está em rascunho. **Não execute `git push`, `gh pr merge`, publicação, deploy, compra real ou comandos irreversíveis sem autorização explícita posterior.** Antes de adicionar arquivos, rode a etapa 05 e revise o diff.

Commits: iuricode/padroes-de-commits, mensagem única, até 100 caracteres, arquivo por arquivo/melhoria por melhoria; backend → domínio → persistência → contratos → integração → Android dados → frontend → homologação.

## Fontes

- `projeto/contracts/openapi.yaml`: verdade do contrato HTTP.
- `projeto/docs/DECISOES_VIGENTES.md`: regras funcionais.
- `docs/08-CORRECOES_EXECUTADAS_V24.md`: correções técnicas e riscos residuais.
- `docs/09-ENTREGA_ANTIGRAVITY_FINAL.md`: detalhes anteriores.
- `docs/10-PROMPT_FINAL_ANTIGRAVITY.md`: prompt anterior.
- `MANIFESTO_SHA256.txt`: inventário e integridade do pacote.
