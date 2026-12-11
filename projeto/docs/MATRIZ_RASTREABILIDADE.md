# Matriz de rastreabilidade entre requisitos, arquivos e testes

| Requisito | Elemento / contrato | Evidência inicial | Pendente |
|---|---|---|---|
| Navegação Bíblia livro → capítulo → versículo | `android/app/.../ui/TelasPortal.kt`; `domain/RepositorioBiblico` | template e estrutura | leitores reais, 66 livros e testes UI |
| Índices de hinos completos | `data/catalogos/indices_hinarios.json` | `tests/test_catalogos.py` | checagem editorial e letras autorizadas |
| Créditos seguros | `contracts/openapi.yaml`, `backend/app/main.py` | `tests/test_openapi.py`, `backend/tests` | backend PostgreSQL e faturamento real |
| Inspiração diária gratuita | `POST /v1/daily/refresh` | teste Pydantic/TestClient | teste de data civil e fallback real |
| Anotações versionadas | `database/android_schema_reference.sql`, `NotasRoom.kt` | teste SQL e verificação de código | teste Room no Android, exportação e salvamento de ciclo de vida |
| PT-BR integral | `docs/DECISOES_VIGENTES.md`, UI Compose | inspeção estática | validação de IA, TalkBack e tradução |
| UI temática | `TemaPortal.kt` | tokens de cores | snapshots Compose, acessibilidade e tema manual |
| Iterações sem publicação | `REGISTRO_DE_REVISOES.md`, `PLANO_DE_FASES_E_PRS.md` | ausência de `.git` | revisão final do usuário |
