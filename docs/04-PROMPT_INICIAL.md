# Prompt inicial para o agente Antigravity

Leia primeiro `AGENTS.md`, `docs/01-ROTEIRO_COMPLETO.md`, `docs/02-AUDITORIA_SEGURANCA.md`, `docs/03-PLANO_GITHUB.md` e `projeto/docs/DECISOES_VIGENTES.md`. A pasta `projeto` contém a base de código existente; **não crie outro aplicativo e não substitua esta arquitetura**.

Meu objetivo é completar o **Portal das Palavras** em pt-BR, com as seis telas, mural diário gratuito, Bíblia contínua, três hinários, favoritos, anotações versionadas, créditos e integração Gemini/SumUp somente no backend.

**Sua primeira tarefa NÃO é programar tudo:**
1. Mostre inventário de módulos atuais e divergências entre código, contratos e documentação.
2. Reproduza os achados SEG-01 a SEG-06 com testes locais, sem acionar provedores externos.
3. Proponha plano de correção em ordem de risco, um arquivo/melhoria por vez, indicando testes afetados.
4. Implemente primeiro SEG-01 (rate limit) e SEG-02 (fila durável/lease) **somente após apresentar o plano**; não habilite produção.
5. Execute testes unitários, integração e E2E locais; documente resultados reais sem confundir HTML com APK.
6. Antes de cada commit, execute auditoria e revisão de diff; não publicar nada na `main`, não fazer push sem autorização.
7. Mensagens de commit no padrão iuricode, somente uma sentença/linha, até 100 caracteres, um arquivo por commit sempre que possível.

Configurações sensíveis não devem ser exibidas nem enviadas a modelos. Não toque em chaves Gemini/SumUp e não ative cobrança real. Pare se depender de permissão de conteúdo, credencial externa ou execução fora do workspace.

Ao concluir a primeira etapa, entregue: arquivo alterado, antes/depois, teste de regressão, risco residual e sugestão de commit (não faça push automático).
