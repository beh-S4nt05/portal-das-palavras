# Protocolo de colaboração — Antigravity e Codex

## Objetivo

Usar o raciocínio do **agente principal do Antigravity** para planejar, implementar, compilar, executar o Android e integrar as camadas; e usar **Codex** como segundo revisor técnico para detectar regressões, falhas de segurança e divergências de contrato. **Um agente não invoca o outro automaticamente a menos que exista integração comprovada** na instalação local.

## Responsabilidades

| Responsável | Atividade | Artefato de evidência |
| --- | --- | --- |
| Antigravity | Abrir e compreender o workspace; rodar scripts 00→05; corrigir Gradle/Compose/Room; testar APK em emulador | logs do Gradle, resultados instrumentados, capturas via ADB |
| Codex | Revisar alterações pontuais, verificar OpenAPI↔FastAPI↔Retrofit, fluxo de créditos, concorrência e segurança; propor testes negativos | revisão de diff, testes executados, achados com prioridade |
| Usuário | Validar UX, licenças, credenciais externas e PRs antes de merge | aprovação explícita |

## Ciclo seguro por tarefa

1. Antigravity escolhe **uma tarefa, um arquivo-alvo e uma hipótese de erro**. Lê contrato e testes.
2. Codex faz **análise somente leitura** e registra risco, teste de reprodução e proposta de correção.
3. Antigravity aplica a alteração, sem executar outra tarefa paralela sobre aquele arquivo.
4. Codex revisa o diff e verifica se o contrato Android/backend e a segurança permaneceram íntegros.
5. Executar testes unitários → integração → Android; salvar evidências. Se falhar, corrigir antes da próxima tarefa.
6. Preparar commit local semântico de uma sentença e até 100 caracteres. **Não publicar antes de revisão expressa**.

## Ordem de fases

1. Corrigir bloqueios do backend e teste PostgreSQL real, sem desativar travas.
2. Auditar regras de negócio, créditos, checkout e worker Gemini.
3. Confirmar compatibilidade OpenAPI, DTOs Kotlin e migrations.
4. Compilar Android, corrigir os erros por arquivo e validar Room/Compose.
5. Testar no emulador (incluindo rotação, telas pequenas, texto ampliado, offline, migrações e autosalvamento).
6. Somente com aprovação: homologar login Google, chamadas Gemini dentro das cotas e SumUp em sandbox, sem pagamentos reais.
7. Classificar licenças de textos bíblicos e letras de hinos; não publicar conteúdo não autorizado.
8. Preparar GitHub em PRs por fase, com revisão final antes de qualquer merge.

## Barreiras obrigatórias

- Nada de pedir ou registrar a chave Gemini em chats, repositório ou APK.
- Não executar dois agentes escrevendo no mesmo arquivo ou branch ao mesmo tempo.
- Não editar `main`, fazer push, merge, deploy ou ativar faturamento sem ordem expressa.
- Não afirmar conclusão do Android sem APK instalado e testes instrumentados reproduzíveis.
- Não preencher hinos automaticamente com letras inventadas ou protegidas sem base jurídica verificável.
- Ante bloqueio, explicar causa e comando reproduzível; não criar resultados fictícios.
