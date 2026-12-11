# Plano de integração futura no GitHub — **não executar agora**

Os documentos e módulos permanecem alteráveis até o usuário dizer explicitamente que terminou as revisões.

| Ordem futura | PR planejado | Conteúdo que deverá conter | Condições de aceite |
|---|---|---|---|
| 01 | `docs/escopo-e-arquitetura` | SDD revisado, ADRs, decisões e rastreabilidade | revisão do usuário |
| 02 | `build/estrutura-android` | Gradle, módulos Kotlin, tema, navegação e recursos | compilar no Android SDK |
| 03 | `data/catalogos-offline` | Importação bíblica, índices e licenças; DAOs | contagens, migração e leitura offline |
| 04 | `feat/leitura-e-hinarios` | Bíblia contínua, seleção livro/cap/vers, hinos | testes UI / sem perda de estado |
| 05 | `feat/notas-e-favoritos` | CRUD, histórico, exportação, restauração | testes de persistência e integridade |
| 06 | `api/contratos-e-seguranca` | FastAPI, autenticação, OpenAPI, PostgreSQL | testes de contrato e segurança |
| 07 | `feat/inspiracao-e-llm` | geração pt-BR, diária grátis, validação | quotas, idempotência, fallback |
| 08 | `feat/creditos-e-compras` | créditos, modal e faturamento | testes de compra/reembolso/recuperação |
| 09 | `test/qualidade-e-publicacao` | CI, testes integração, acessibilidade, artefato | validação final antes de merge |

**Política dos commits futuros:** commits pequenos e temáticos por fase; PR independente por mudança; validação automatizada e revisão antes de mesclar; não empilhar mudanças de outras fases num único PR. Esta tabela é roteiro, não histórico de PRs abertos.
