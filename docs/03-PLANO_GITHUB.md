# GitHub — plano de commits e PRs sem publicar material crítico

Repositório: `https://github.com/beh-S4nt05/portal-das-palavras` (público). A `main` contém o commit inicial e a fase documental está em **PR #1 (rascunho)** com **11 commits, um por arquivo**. Não alterar a `main` antes da aprovação final.

## Estratégia de PRs empilhados (stacked)
A documentação ainda não foi mesclada. Para não misturar documentação e backend em um só PR:

| Fase | Branch proposta | Base do PR draft | Conteúdo |
| --- | --- | --- | --- |
| 01 | `docs/01-escopo-arquitetura` | `main` | PR #1 já aberto |
| 02 | `feat/02-backend` | `docs/01-escopo-arquitetura` | Configuração, rotas, autenticação e testes |
| 03 | `feat/03-dominio` | `feat/02-backend` | Casos de uso de créditos e diária, testes |
| 04 | `feat/04-persistencia` | `feat/03-dominio` | SQLAlchemy, PostgreSQL, Alembic e tests |
| 05 | `feat/05-contratos` | `feat/04-persistencia` | OpenAPI + DTOs Kotlin e verificadores |
| 06 | `feat/06-integracoes` | `feat/05-contratos` | Gemini e SumUp **sandbox**, sem chaves |
| 07 | `feat/07-android-dados` | `feat/06-integracoes` | Room/offline, anotações, favoritos, catálogo permitido |
| 08 | `feat/08-frontend` | `feat/07-android-dados` | Compose, navegação, temas e acessibilidade |
| 09 | `test/09-homologacao` | `feat/08-frontend` | CI, instrumentados, E2E e documentação de release |

**Importante:** como a base de cada PR depende da anterior, a revisão final mescla/rebaseia na ordem acima e reorienta o PR seguinte à `main` à medida que a cadeia é integrada. Nunca executar squash dos commits se o histórico por arquivo for requisito de aceitação.

## Preparação do Git (Linux)
```bash
mkdir -p ~/Projetos
cd ~/Projetos
git clone https://github.com/beh-S4nt05/portal-das-palavras.git
cd portal-das-palavras
git fetch origin
git switch -c feat/02-backend origin/docs/01-escopo-arquitetura
```

**Não copiar a árvore inteira de uma vez.** Depois de revisar UM arquivo da fase, copie-o da pasta local de desenvolvimento, verifique o diff e só então faça commit:
```bash
mkdir -p backend/app/core
cp /CAMINHO/PORTAL_DAS_PALAVRAS_HANDOFF_SEGURANCA_V23/projeto/backend/app/core/config.py backend/app/core/config.py
python3 /CAMINHO/PORTAL_DAS_PALAVRAS_HANDOFF_SEGURANCA_V23/scripts/auditar_publicacao.py .
git diff --check
git add backend/app/core/config.py
git diff --cached --check
git diff --cached --name-only
git diff --cached
git commit -m ':sparkles: feat(api): configurar ambiente seguro'
```
Repita para cada arquivo **somente após testes pertinentes** e revisão do diff. Evite `git add .` e `git add -A` até executar os scanners; prefira `git add <arquivo>`.

## Regras de commit
Adotar [iuricode/padroes-de-commits](https://github.com/iuricode/padroes-de-commits): `:emoji: tipo(escopo): melhoria` em **uma única frase e uma linha**, até 100 caracteres. Preferir um arquivo por commit e sempre uma mudança funcionalmente isolada.

Exemplos:
```text
:see_no_evil: chore: bloquear arquivos sensíveis
:sparkles: feat(api): validar identidade Google
:bug: fix(creditos): impedir reserva duplicada
:white_check_mark: test(api): cobrir limite de requisições
:books: docs: documentar contrato de compra
```

## Antes de qualquer push
1. Rodar testes, auditoria de publicação e `git diff --check`.
2. `git status --short` e `git diff --cached --name-only` devem mostrar **somente os arquivos previstos**.
3. Verificar licenças de fontes, tradução bíblica, letras e identidade visual.
4. Garantir que `.env`, `.key`, `.jks`, `.db`, `.sqlite`, ZIPs, previews, `google-services.json`, certificados, dumps e dados reservados estejam fora da área preparada, inclusive do histórico.
5. Rodar analisadores de segredo e de dependência (por exemplo `gitleaks`, `pip-audit`, Dependabot/CodeQL conforme disponibilidade), além do script local de triagem; não assumir que o script substitui SAST.
6. Abrir PR como **draft**, nunca com merge automático. CI deve bloquear se teste, análise de segredo ou compilação falhar.
7. Requerer revisão e aprovação final antes de qualquer merge/release. Revisar branch protection e secret scanning nas Settings do repo.

## Ação manual do GitHub ao final
Publicar `feat/02-backend` (após revisão local) e criar PR com **base `docs/01-escopo-arquitetura`**, não `main`; repetir bases da tabela. Após a aprovação final, mesclar PR #1 primeiro e reorientar cada PR seguinte em ordem, confirmando diff e testes após cada merge. Não assumir que retarget é automático.
