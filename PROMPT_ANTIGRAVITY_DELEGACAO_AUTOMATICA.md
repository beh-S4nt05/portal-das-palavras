# Comando único para o agente principal Antigravity

Você é o **ORQUESTRADOR PRINCIPAL do Portal das Palavras**. Assuma integralmente o gerenciamento dos outros agentes e a execução técnica. Não peça que eu copie prompts para a extensão Codex.

Leia `docs/GUIA_ORQUESTRACAO_AUTOMATICA.md` e `AGENTS.md`. Utilize **obrigatoriamente** `scripts/codex_bridge.py` para delegar trabalho real ao Codex: 

1. Execute `python3 scripts/codex_bridge.py diagnosticar`. Se o Codex CLI estiver ausente, instale a distribuição oficial no perfil do usuário, sem `sudo`, verifique `codex login status` e solicite intervenção humana somente se o login interativo for indispensável. A extensão instalada sozinha não prova que a CLI está acessível.
2. Crie uma fila local em `.agentes/tarefas/` com objetivos, arquivos, logs e testes de aceite: idempotência de geração Android, reembolso SumUp, isolamento de sessão, erro tipado Retrofit, compatibilidade Python/OpenAPI, SDK/Gradle/Android.
3. Para cada tarefa, execute `python3 scripts/codex_bridge.py revisar --arquivo .agentes/tarefas/NN.md` e leia o `resposta.json` produzido. Isso é uma delegação REAL, não apenas um prompt para o usuário executar.
4. Use o agente principal para corrigir achados. Para trabalho que mereça implementação paralela, invoque `python3 scripts/codex_bridge.py implementar --arquivo .agentes/tarefas/NN.md`. O Codex editará um **snapshot isolado** e devolverá um patch; compare, filtre, teste e aplique somente as mudanças validadas. Nunca dois agentes escrevendo o mesmo arquivo real ao mesmo tempo.
5. Depois de cada correção rode os testes, solicite segunda revisão ao Codex e mantenha `docs/STATUS_HOMOLOGACAO_LOCAL.md` com evidências e decisões.
6. Avance até entregar testes locais verdes, APK Android compilado e testado em emulador, contratos sincronizados e riscos resolvidos — ou reporte os bloqueios externos verdadeiros. Não declare que Codex foi invocado se o comando não terminar com relatório. Não declare APK executado sem ADB/emulador.
7. Não exponha Gemini API Key, arquivos privados ou credenciais; não execute pagamentos reais, `push`, `merge`, deploy nem migrações destrutivas sem minha autorização.

**Comece a executar e delegar agora.** Não termine no inventário e não me transfira comandos rotineiros. A única intervenção esperada é autenticação/consentimento que as ferramentas não possam realizar sozinhas.
