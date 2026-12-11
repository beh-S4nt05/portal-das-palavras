# Matriz de testes que devem passar antes do lançamento

| Fluxo | Unitário | Integração | Android instrumentado | Real/sandbox |
| --- | --- | --- | --- | --- |
| Inspiração diária gratuita por data e fuso | Sim | SQLite e PostgreSQL | Abrir em dias diferentes, offline | Gemini opcional, fallback obrigatório |
| Expansão de cartões 7→14→21 | Sim | Não depende backend | Compose 320–840dp | Não |
| Bíblia: livro→capítulo→versículo→leitura contínua | Referências 66 livros/limites | Banco local e migrações | Scroll, back, rotação, offline | Fonte bíblica autorizada |
| Hinários 639/580/613 | Números e títulos pré-empacotados em XML | Parser XML e índice local | Leitura integral de versão permitida | Manifesto de direitos |
| Favoritos e notas | Estados, versões, exportação | Room transacional | Morte de processo, rotação, logout | Não enviar nota ao Gemini |
| Saldo e cobrança unitária | Reserva, crédito e débito idempotentes | PostgreSQL + concorrência (10/100) | Modal quando saldo zero | Gemini em quota limitada |
| Compras de créditos | Preços 450/1100/2400, idempotência | SumUp sandbox, timeout/retry/reembolso | Checkout com retorno controlado | Sandbox oficial do recebedor |
| Autenticação | ID token validado, issuer/audience | Google OAuth teste | Login/reinstalação/troca aparelho | Projeto Google configurado |
| Segurança | Rate limit, input bounds, proteção de segredos | Testes de carga, fila durável e logs | Sem HTTP claro, APK sem credenciais | SAST/dependências verificados |
| Idioma/acessibilidade | Textos pt-BR | Erros API padronizados | TalkBack, fonte ampliada, dark mode | Mensagens IA só pt-BR |

## Gates
- **G1:** Python (pytest), Kotlin/JVM e OpenAPI compatíveis sem falhas.
- **G2:** PostgreSQL real isolado, idempotência de compras e fila de geração com lease.
- **G3:** Gemini e SumUp sandbox, sem custos reais; comprovantes válidos.
- **G4:** APK compilado e instrumentados em emulador, screenshots via ADB.
- **G5:** scanner de publicação, licenças, segurança, revisão humana e PRs draft.

Sem G1–G5 não declarar aplicação homologada, nem fazer merge na `main`.
