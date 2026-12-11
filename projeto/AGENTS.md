> **ATUALIZAÇÃO V2.4:** Correções de claim exclusivo, limite por identidade, validação de referências, filtro de idioma, importação segura e rascunhos já implementadas localmente. Não refazer esses módulos; rodar testes e focar na compilação Android e homologação real. Ver `docs/08-CORRECOES_EXECUTADAS_V24.md` e `docs/09-ENTREGA_ANTIGRAVITY_FINAL.md` a partir da raiz.

# AGENTS.md — Portal das Palavras (regras permanentes para Antigravity/Codex)

## Objetivo e precedência
Aplicativo Android nativo de inspiração cristã. O mural diário é o produto principal. Consulte `../docs/01-ROTEIRO_COMPLETO.md`, `../docs/02-AUDITORIA_SEGURANCA.md` e `projeto/docs/DECISOES_VIGENTES.md` antes de editar. Em conflito, preserve decisões recentes do usuário e sinalize dúvidas substantivas; nunca suponha que previews são a versão Android.

## Arquitetura obrigatória
- Android Kotlin, Jetpack Compose, MVVM, Clean Architecture, Room/SQLite offline, Hilt e Retrofit/HTTPS.
- Backend FastAPI/Python, PostgreSQL, migrações Alembic, autenticação validada, OpenAPI e testes.
- Contratos backend/frontend como fonte única; qualquer mudança coordena OpenAPI, Pydantic, DTOs Kotlin e testes.
- Geração Gemini e SumUp somente pelo servidor; chave privada jamais no APK nem no Git.
- Atualização diária gratuita, geração extra com 1 crédito após sucesso, pacotes 5/R$4,50, 15/R$11, 30/R$24.
- UI/erros/conteúdo 100% pt-BR; preservar seis telas, seletor bíblico sem quantidades laterais, leitura contínua, três hinários e notas versionadas.

## Regras de execução
1. Trabalhe por fase e por arquivo; investigue o estado antes de modificar. Não reescreva a arquitetura nem o projeto inteiro.
2. Corrija vulnerabilidades P1 antes de conectar provedores reais. Testes simulados não significam E2E real.
3. Antes de cada alteração, descreva objetivo, arquivo, contrato impactado e teste de aceitação. Faça diff após a mudança.
4. Não execute cobranças reais, deploy, migração destrutiva, remoção de dados, comandos fora do workspace, push ou merge sem revisão e autorização expressa.
5. Nunca leia/importe segredos externos, dumps pessoais, letras/versões sem licença ou arquivos fora do workspace sem necessidade explícita.
6. Não publique previews HTML, screenshots, arquivos ZIP, acervos protegidos, certificados, chaves, dumps nem dados de usuário.
7. Não gerar 'sucesso' fictício: compile Android com SDK/emulador antes de declarar APK validado; teste PostgreSQL, Gemini e SumUp apenas em ambientes homologados.
8. Commits semânticos do padrão iuricode, um arquivo ou melhoria isolada por commit, mensagem em linha única, até 100 caracteres. PR por fase sempre em rascunho.
9. Mantenha a `main` intacta até validação final do usuário. Use branches/PRs empilhados conforme `../docs/03-PLANO_GITHUB.md`.
10. Registre arquivos, testes, riscos pendentes e critérios de aceite em cada etapa; pare diante de bloqueio de segurança.

## Primeira tarefa obrigatória
Verificar `../docs/02-AUDITORIA_SEGURANCA.md` e executar `python3 ../scripts/auditar_publicacao.py .` e `bash ../scripts/testar_base.sh`. **Não** começar pelo frontend nem integrar Gemini/SumUp com dinheiro real.
