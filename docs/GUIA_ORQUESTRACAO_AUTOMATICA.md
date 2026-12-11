# Delegação automática: Antigravity → Codex CLI — V2.5.2

## Diferença importante

A extensão Codex instalada no editor **não oferece necessariamente uma caixa de entrada externa** que o Antigravity possa controlar. A forma oficialmente automatizável é `codex exec`, ou o Codex SDK/App Server para uma integração mais profunda. **Codex CLI e extensão compartilham a autenticação local**, mas uma tarefa `codex exec` não aparece automaticamente como uma mensagem na conversa aberta da extensão.

O Antigravity continua agente principal. Ele chama a ponte `scripts/codex_bridge.py` para enviar tarefas ao Codex, receber resultado estruturado e decidir correções. O usuário não precisa copiar prompts entre chats.

## Instalação sem alterar o workspace

Extraia o **ZIP de atualização V2.5.2** por cima da raiz atual do projeto. Esta atualização contém apenas arquivos novos (`scripts/codex_bridge.py`, testes e documentos da integração); **não substitui** `AGENTS.md`, backend ou Android.

A partir da raiz do workspace:

```bash
python3 scripts/codex_bridge.py diagnosticar
```

Se a CLI não estiver no PATH, o **Antigravity** deve verificar a instalação local e, se necessário, instalar a CLI oficial em espaço de usuário:

```bash
npm install -g @openai/codex
```

Se faltar autenticação, **apenas o login inicial** requer interação do proprietário:

```bash
codex login
```

A chave **Gemini / Google AI Studio NÃO autentica Codex**. O Codex reutiliza login da extensão somente quando ambos compartilham o mesmo usuário e diretório de credenciais.

## Delegação sem comandos manuais do usuário

O agente Antigravity deve escrever uma tarefa em `.agentes/tarefas/NN-descricao.md` e chamar automaticamente:

```bash
python3 scripts/codex_bridge.py revisar --arquivo .agentes/tarefas/01-diagnostico.md
```

A ponte cria uma cópia **filtrada** do projeto e chama o Codex no modo somente leitura. O resultado será salvo em `.agentes/codex/<ID>/resposta.json` e `.agentes/codex/<ID>/resultado_execucao.json`.

Para delegar uma **implementação de código** ao Codex, sem conflito de escrita entre os agentes:

```bash
python3 scripts/codex_bridge.py implementar --arquivo .agentes/tarefas/02-correcao.md
```

O Codex trabalha **somente na cópia isolada**. A ponte retorna o patch `.agentes/codex/<ID>/alteracoes.patch`; o agente principal lê o relatório e o patch e somente depois decide aplicar as alterações no workspace real, mediante revisão de segurança e testes. **Não aplicar patches recebidos cegamente**.

### Protocolo de cada tarefa

1. Antigravity descreve objetivo, arquivos afetados, reprodução e critérios de aceite.
2. Envia a tarefa via `codex_bridge.py revisar` e inspeciona `resposta.json`.
3. Corrige diretamente ou delega via `codex_bridge.py implementar` em snapshot.
4. Compara patch, rejeita alterações fora do escopo, valida `git apply --check` onde aplicável e integra apenas mudanças revisadas.
5. Roda testes relevantes, solicita segunda revisão do Codex e registra o status de cada gate.
6. Se Codex classificar `CORRIGIR` ou `BLOQUEAR`, não libera a fase sem resolver ou documentar o bloqueio.

## Proteções e limites

- Executa Codex em **cópia temporária filtrada**, sem `.env`, bancos, credenciais, capturas ou artefatos privados conhecidos. A proteção é por padrões e **não constitui garantia absoluta** contra qualquer dado sensível; revisar a árvore antes de delegar.
- Remove do ambiente do processo variáveis relacionadas a chaves, tokens, segredos, Gemini e SumUp; a autenticação Codex deve estar no armazenamento local da CLI.
- `revisar`: `codex exec --sandbox read-only`.
- `implementar`: `codex exec --sandbox workspace-write` no snapshot, com patch separado.
- **Nunca** dar `danger-full-access`, executar `codex mcp-server` obsoleto, nem permitir publicação, instalação global via `sudo`, migração destrutiva, pagamentos reais ou exposição de API keys sem aprovação.
- Se `codex` não estiver instalado/autenticado, a ponte **falha explicitamente**. Não inventar que a revisão foi feita.
- O resultado do Codex pode ser incorreto; revisão independente não substitui testes funcionais e instrumentados.
- Gerar relatórios sob `.agentes/codex/` e garantir que `.agentes/` esteja ignorado pelo Git antes de preparar commits.

## Primeiro lote obrigatório

Encaminhe ao Codex as quatro falhas da revisão: (1) reuso de chave idempotente Android após timeout; (2) reconciliação idempotente de reembolsos SumUp; (3) isolamento de sessão após logout; (4) tratamento tipado de erros HTTP por `codigo`. Também verificar o erro de contrato OpenAPI e a configuração Android/Gradle. Priorizar alto risco antes de ativar a chave Gemini em chamadas reais.

O Antigravity tem autonomia para executar os comandos, instalar dependências de usuário e prosseguir, mas não para fazer `push`, `merge`, deploy ou pagamento real sem aprovação.

## Fontes oficiais

- Codex non-interactive: https://learn.chatgpt.com/docs/non-interactive-mode
- Codex CLI: https://learn.chatgpt.com/docs/cli
- Codex SDK/App Server: https://learn.chatgpt.com/docs/codex-sdk
- Autenticação compartilhada CLI e extensão: https://learn.chatgpt.com/docs/auth
- Antigravity agents: https://antigravity.google/docs/subagents
