# Estado do código V1.7 — revisão técnica

Data de referência: 24/11/2026. **Não é homologação de produção.**

| Área | Código implementado | Evidência | Limitação antes de lançar |
| --- | --- | --- | --- |
| Configuração | Variáveis de ambiente e bloqueios de segurança | Testes Python | Credenciais reais e infraestrutura |
| Autenticação | Obtenção de ID token no Android e verificação Google no FastAPI | Testes de formato/autorização falsa | OAuth Client ID e login real no dispositivo |
| Créditos | Carteira, reserva, débito único, histórico e idempotência por geração | Testes SQL/HTTP | Concorrência multi-worker, limites e PostgreSQL real |
| Inspiração diária | Uma por data America/Manaus, acervo original local, custo zero | Teste de repetição e saldo | Modo remoto diário com controle de cota gratuita |
| Gemini | Adaptador API com JSON e filtro básico de resultado | Mock HTTP | Credencial, cota real, auditoria semântica e editorial |
| SumUp | Criação, recuperação por referência e verificação servidor a servidor | Mock HTTP | Sandbox real, reembolso, conciliação, regras Google Play |
| API | Oito rotas REST, erros tipados e OpenAPI | Testes FastAPI/TestClient | TLS, observabilidade, rate limits, infraestrutura |
| Notas | DAO Room transacional, versões, exclusão lógica, exportação SAF | Inspeção de código | Build Android e testes de dispositivo/rotatividade |
| Favoritos | Persistência Room com alternância transacional | Inspeção de código | Testes Android instrumentados |
| Bíblia | Índice dos 66 livros e fluxo de seleção; leitura incremental de JSON licenciado | Compilação do domínio | Texto integral autorizado, testes de rolagem e restauração |
| Hinários | Loader e pesquisa por número/título, três coleções | Validador JSON 1662 | Aprovação de títulos, letras e autoria |
| Home | 21 cartões editoriais originais em três níveis, 3 cards de hinos | Compilação de domínio | UI instrumentada e revisão editorial |
| Tema | Claro inicialmente, escolha escuro persistida | Código Compose | Teste Android real |
| Documentação | Contrato, política de publicação e roteiro | Verificações locais | Revisão final do proprietário |

## O que não deve ser afirmado

Não há APK validado, banco PostgreSQL executado, consumo real da conta Gemini,
pagamentos SumUp reais, licença global de hinários ou tradução bíblica integral distribuível.
O código Android depende de compilação com Android SDK e Gradle Wrapper oficial.

## Estrutura de commits futuros

Fase 1 (documentação) já possui PR #1 em rascunho. Publicar as próximas fases em PRs distintos,
começando por backend e deixando frontend por último. Para cada arquivo ou correção independente,
um commit semântico **de uma linha e com até 100 caracteres**:

```text
:sparkles: feat(api): adicionar persistência de carteiras
:sparkles: feat(api): garantir idempotência das gerações
:white_check_mark: test(api): validar cobrança única
:sparkles: feat(domain): modelar livros e referências
:sparkles: feat(data): salvar versões das anotações
:sparkles: feat(android): implementar navegação bíblica
:bug: fix(android): preservar notas ao trocar de tela
```

Não enviar previews, ZIPs, dados reservados, tokens, bases preenchidas ou letras sem licença.

## Validação final deste pacote

- **52 testes Python aprovados; 1 ignorado intencionalmente** por falta de catálogo licenciado.
- Migração Alembic `0001` executada e conferida em SQLite de desenvolvimento.
- Modelos Kotlin de domínio compilados por `kotlinc` (sem Android SDK).
- Recuperação idempotente de checkout após timeout testada; não cria novo pagamento de estado incerto.
- Nenhum APK compilado, nenhuma integração externa real ativada e nenhum arquivo publicado no GitHub.

**Pendências de produção incontornáveis:** SDK e build Android, credenciais Google válidas,
PostgreSQL implantado, testes reais Gemini/SumUp em sandbox, jobs duráveis, conciliação e
reembolso, limites/rate limiting, revisão de regras Google Play e direitos de acervos.
