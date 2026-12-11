# Plano de execução autônoma e verificação por gates

Este documento substitui o formato de execução manual do `COMECE_AQUI.md` **para o agente**. O usuário abre o workspace e envia o prompt uma vez; o agente executa comandos e corrige problemas.

## Gate 0 — inventário e ambiente

- Verificar integridade, caminhos, Git remoto, estado de alterações e regras AGENTS. Não executar `git add .` num repositório existente.
- `bash passos/00_verificar_pacote.sh`. Interpretar alterações posteriores a extração como mudanças legítimas; arquivar o relatório de integridade antes da primeira edição.
- `bash scripts/configurar_backend_autonomo.sh` cria `.venv-portal` isolado em `projeto/backend`, detectando Python >=3.11. Não depender do Python ativado no terminal.
- Se não houver Python adequado, instalar via mecanismo do ambiente se permitido; não modificar testes para esconder incompatibilidade.

## Gate 1 — backend/contratos

- Rodar `bash passos/01_testes_locais.sh` com o Python adequado. Registrar versão do FastAPI/Pydantic.
- Investigar `test_gates_v24.py` usando diff de schemas; comparar erros de contrato e mudanças de versões. Atualizar `openapi.yaml` **somente após** revisão dos DTOs Kotlin/Pydantic e teste de compatibilidade.
- Confirmar `pip install -e . -r requirements-dev.txt` sem erro de descoberta de pacotes.

## Gate 2 — correções de segurança do relatório Codex

- Risco 1: preservar a chave idempotente e o ID de operação Android em falha de rede e reconsulta; duas tentativas devem debitar no máximo uma vez.
- Risco 2: pagamentos reembolsados/chargeback após VERIFIED; ledger compensatório idempotente e política explícita para saldo já gasto.
- Risco 3: limpeza total de estado ao sair/trocar usuário; descartar callbacks de outra sessão.
- Risco 4: decodificar ApiError por campo `code`; distinguir INSUFFICIENT_CREDITS de CONFLICT.
- Em todos os casos: teste de falha antes, correção mínima, teste de sucesso depois. Revisão independente.

## Gate 3 — Android/SDK/Gradle

- `bash passos/02_diagnosticar_android.sh`, resolver `ANDROID_HOME`, SDK Platform 36 e Gradle Wrapper com fontes oficiais e verificação. Nenhum download inseguro, nem `sudo` sem consentimento.
- `bash passos/03_preparar_e_compilar_android.sh`, corrigir erros reais incrementalmente. Gradle JDK compatível com plugin; não assumir que o Java padrão do SO é o correto.
- Testes instrumentados de Room/Compose, rotação, offline, notas e autenticação; `bash passos/04_testar_emulador_android.sh`. Só atribuir "print real Android" a captura ADB do app instalado.

## Gate 4 — integrações e publicação segura

- Integração Gemini: chave e modelo via variáveis do backend, quotas/limites e chamadas reais só com autorização clara; nenhuma chave em frontend/prompt/log.
- Testar PostgreSQL local/containerizado, contrato HTTP e modelo de reconciliação de SumUp usando sandbox, não pagamento real.
- `bash passos/05_auditar_publicacao.sh`; revisar segredos também no histórico, licenças e dados reservados; `git diff --check`, testes e CI.
- PRs em rascunho com commits pequenos, **não fazer push ou merge sem aprovação**.

## Papel do revisor (Codex)

Revisar mudanças prontas em modo somente leitura e pedir evidências concretas. Se não houver integração real com a extensão, o agente principal mantém o trabalho e produz `docs/REVISAO_PARA_CODEX.md` contendo caminhos, patches, testes reproduzíveis e achados abertos; o usuário só transfere o relatório uma vez ao Codex. Não confundir "li instruções" com "invoquei Codex".

## Evidência para cada fase

Registrar em `docs/STATUS_HOMOLOGACAO_LOCAL.md`: gate, status (`APROVADO`, `FALHOU`, `BLOQUEADO`, `NÃO EXECUTADO`), comandos, ambiente, arquivos modificados, testes e logs, risco residual e próxima ação autônoma. **Se bloqueado, avance para um gate independente, e não peça confirmação para correção banal.**
