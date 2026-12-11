# Como executar os testes V1.8

## Requisitos

Python 3.11+, `pytest`, `pytest-cov`, `FastAPI`, `SQLAlchemy`, `httpx`, `uvicorn`, `pydantic`, `pydantic-settings`, `PyYAML` e `alembic`.

Para a prova independente do domínio Kotlin: `java` e `kotlinc` instalados.

Para a prova de interface **do HTML demonstrativo**, opcionalmente Chromium, Playwright e o arquivo HTML mantido fora do repositório.

## Instalação local

```bash
cd backend
python -m pip install -e . pytest pytest-cov httpx pyyaml playwright
cd ..
```

## Executar todas as suítes

```bash
python -m pytest -q tests backend/tests \
  --cov=backend/app --cov-report=term-missing \
  --cov-report=xml:relatorios/cobertura_backend_v18.xml \
  --junitxml=relatorios/testes_v18_junit.xml
```

## Executar por grupo

```bash
# Unitários de backend e domínio Kotlin
python -m pytest -q backend/tests/test_unitarios_ampliados.py \
  backend/tests/test_identidade_google_mock.py tests/test_dominio_kotlin_jvm.py

# Funcionais HTTP
python -m pytest -q backend/tests/test_funcionais_ampliados.py

# Integração banco/migrações/worker
python -m pytest -q backend/tests/test_integracao_migracoes_e_worker.py \
  tests/test_contratos_cruzados.py

# E2E da API servida realmente por TCP local
python -m pytest -q backend/tests/test_e2e_tcp_real.py

# E2E apenas da prévia HTML, se a prévia tiver sido fornecida
PORTAL_PREVIEW_HTML=/caminho/privado/index.html \
  python -m pytest -q tests/test_e2e_previa_chromium.py
```

Os testes de API usam apenas bancos locais temporários, identidades injetadas no teste e provedores falsos. **Não configurar credenciais reais na suíte de testes.**

## Ensaios adicionais necessários para homologar

- Instalar Android SDK, Gradle Wrapper e emulador e executar testes instrumentados Room/Compose.
- Iniciar PostgreSQL isolado e verificar transações concorrentes entre múltiplos processos.
- Configurar Gemini e SumUp em ambientes oficiais de teste, com cotas e valores controlados.
- Repetir os cenários com autenticação OAuth real, aparelho Android, logs sem segredos e validação de licenças.
