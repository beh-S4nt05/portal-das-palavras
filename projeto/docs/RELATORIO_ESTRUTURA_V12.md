# Relatório técnico v1.2 — estrutura e templates

**Estado:** revisão aberta, sem publicação GitHub.

## Componentes criados
1. Projeto Android de módulos `app`, `domain`, `data` com Gradle preliminar e Compose.
2. Classes POO e contratos de repositórios desacoplados em `:domain`.
3. Entidades Room e DAO de notas/revisões, com gravação atômica sem `REPLACE` destrutivo.
4. Contratos Retrofit Kotlin e OpenAPI alinhados às sete rotas de backend.
5. Backend FastAPI que falha fechado até autenticação e serviços reais serem implementados.
6. SQL de referência Android/SQLite e PostgreSQL; 18 tabelas no DDL Android.
7. Arquivo de índices de 1.662 hinos (640 + 581 + 441), sem letras neste pacote.
8. Documentação de decisões, revisões, rastreabilidade, testes e futuros PRs.

## Validação
Os testes Python podem ser executados com `python -m pytest -q tests backend/tests` a partir da raiz. O resultado efetivo desta geração será indicado na resposta de entrega.

## Limitações explícitas
- Sem Gradle Wrapper JAR, Android SDK nem build Kotlin/Android executado.
- As versões de dependência da matriz Gradle são preliminares e devem ser verificadas na fase de compilação.
- Room só implementa duas tabelas neste ponto; o restante é DDL de referência.
- Sem importação de Bíblia integral, autorização de letras ou prova de créditos autorais individuais.
- Sem provedor LLM ativo, pagamento, autenticação, migrações, backend financeiro real, conta, backup funcional ou exportação de notas.
- Componentes Compose são *templates*, não telas finalizadas. Futuras alterações do usuário prevalecem.
