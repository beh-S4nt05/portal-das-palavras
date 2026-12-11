# Auditoria defensiva de segurança — V2.3 (24/11/2026)

**Escopo:** inspeção local do pacote V2.1 e da prévia HTML V2.2; não é pentest em produção nem varredura autenticada externa. Prioridades refletem risco e prontidão; a presença de um item não prova que foi explorado por terceiros.

## Evidências reprodutíveis
- `PYTHONPATH=.:backend python -m pytest -q --disable-warnings`: **137 passaram, 1 ignorado**, 2 avisos; teste de backend e domínio em simulação/SQLite.
- Prova negativa executada: `BibleReference(book_code='ZZZ', chapter=99999, verse=99999)` **foi aceito** pelo modelo Pydantic.
- Prova negativa executada: cartão integralmente em inglês, sem as frases da pequena blacklist, **passou** por `validate_card_ptbr`.
- **Prova de concorrência executada:** 2 workers sobre a mesma geração chamaram o provedor **2 vezes**, com apenas 1 débito; `python3 scripts/testar_concorrencia_geracao.py` reproduz sem chamadas externas.
- APK Android, PostgreSQL real, credenciais Google/Gemini, conta SumUp, riscos de dependências CVE e assinatura Android **não foram testados** neste ambiente.
- Diff remoto: PR #1 somente documentação, branch `main` preservada; este material não foi publicado no GitHub.

## Matriz de achados
| ID | Severidade | Evidência (base V2.1) | Risco e ação | Estado |
| --- | --- | --- | --- | --- |
| SEG-01 | **Alta / bloqueia produção** | `backend/app/main.py` não implementa rate limit; erros 429 só estão previstos no contrato | Chamadas excessivas aumentam custo, carga e abuso. Adicionar limites por identidade/IP e quotas por operação em backend com armazenamento compartilhado (Redis/PostgreSQL); teste 429 e retry. | Pendente |
| SEG-02 | **Alta / bloqueia produção** | `backend/app/main.py:post_extra` usa `BackgroundTasks`; `backend/app/worker.py` varre `PENDING` sem lease/claim por worker | Em teste local 2 workers chamaram o gateway 2 vezes para 1 operação; implementar fila durável, claim atômico, timeout, estado PROCESSING, watchdog, idempotência e compensação. | **Reproduzido** |
| SEG-03 | **Alta / risco de perda de dados** | `android/.../PortalViewModel.kt:salvarNotaAgora()` dispara salvamento assíncrono e troca de nota sem esperar conclusão | Edicões podem ficar sem confirmação persistida, com flag global ligada à nota errada em falha; serializar autosave, manter rascunho/versionamento e testes de morte do processo. | Pendente |
| SEG-04 | **Média** | `backend/app/contracts.py:BibleReference` só valida formato/comprimento e valores >=1 | Referência falsa ou capítulo/versículo impossível pode ser aceito; validar código contra 66 livros e limites reais por livro/capítulo antes da geração/publicação. | Reproduzido |
| SEG-05 | **Média** | `backend/app/gemini.py:validate_card_ptbr()` contém apenas checagens de tamanho e pequenas expressões em inglês | Texto integral em inglês foi aceito; adicionar verificação robusta de idioma e moderação editorial, casos negativos automatizados. | Reproduzido |
| SEG-06 | **Média** | `android/app/.../PortalViewModel.kt:importarLetras()` usa `stream.readBytes()` **antes** de testar 5 MB | Arquivo muito grande pode consumir memória e travar o app; ler em blocos e abortar ao exceder limite. | Confirmado no código |
| SEG-07 | **Média / dependência externa** | `backend/app/payments.py:find_by_reference` consulta por filtro; recuperação após timeout é baseada nesse contrato | Confirmar suporte e forma da resposta no sandbox SumUp; adicionar conciliação e testes de falha/reembolso antes de aceitar cobranças reais. | Não homologado |
| SEG-08 | **Média / distribuição** | `backend/pyproject.toml` usa intervalos amplos de versões; wrapper Gradle incompleto na base | Resolver locks de dependências, gerar SBOM, `pip-audit`/Dependabot, Gradle wrapper validado e CI reprodutível. | Pendente |
| SEG-09 | **Bloqueio legal/publicação** | A base V2.1 preserva índices e exemplos de hinos, mas há versões jurídicas ainda pendentes | Não publicar acervo sem verificação por versão, autoria/tradução e autorização aplicável. | Pendente |
| SEG-10 | **Bloqueio de produção** | OAuth real, PostgreSQL real, APK, fluxo SumUp/Gemini e políticas de pagamentos não foram homologados | Executar testes instrumentados e de integração real em sandbox; decidir distribuição via Play/fora dela. | Pendente |

## Controles positivos observados
- `AndroidManifest.xml`: `usesCleartextTraffic=false`, `allowBackup=false`, apenas Activity de lançamento exportada explicitamente.
- `backend/app/core/security.py`: valida tokens Google contra cliente esperado, `iss`, `sub`; não confia diretamente em usuário fornecido pelo Android.
- `backend/app/core/config.py`: falha fechada se faltar chave para modo Gemini; impede SumUp live nesta fase.
- `backend/app/domain_service.py`: confere moeda, valor, referência e identificador do comerciante, confere usuário da compra e possui ledger idempotente/constraints.
- `android/data/.../ConexaoPortal.kt`: chave de API Gemini e token SumUp não existem no cliente; token de identidade mantido em memória.

## Riscos não avaliados (não declarar seguro)
CVE de dependências, SAST completo, varredura de segredos em todo o histórico Git, criptografia de dados em repouso além da proteção do Android, cert pinning (se aplicável), OAuth real, webhooks SumUp, políticas Play Billing, direitos autorais por letra, Android 36 em dispositivo, falhas após reboot e testes de indisponibilidade de rede.

## Política de aprovação
Todos os achados SEG-01, SEG-02 e SEG-03 precisam de correção testada antes de teste produtivo; SEG-04 e SEG-05 antes de gerar conteúdo público; SEG-06 antes de liberar importação livre; SEG-07 e SEG-10 antes de habilitar compras. Revisão humana final obrigatória.
