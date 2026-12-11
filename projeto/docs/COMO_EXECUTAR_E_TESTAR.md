# Instalação, execução e testes — V1.7

## Backend

Pré-requisitos: Python 3.11+, PostgreSQL para integração operacional e uma identidade
Google OAuth validável. Execute em ambiente isolado:

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -e .
pip install -r requirements-dev.txt
pytest -q tests ../tests
```

Configure **fora do Git** as variáveis descritas em `backend/.env.example`.
Sem autenticação, DB e Gemini, o backend retorna erro seguro e **não** executa
geradores externos nem cobranças. Para migrações controladas:

```bash
DATABASE_URL='postgresql+psycopg://usuario:senha@127.0.0.1:5432/portal' \
  python -m alembic upgrade head
```

Não publique essa URL contendo senha em logs, histórico compartilhado ou Git.
Para ambiente operacional, configure segredos por gerenciador adequado.

## Android

Requisitos: JDK 17, Android SDK 36 e Gradle compatível. Não há JAR de
Gradle Wrapper neste pacote. Use o Gradle oficial para gerar o wrapper.
Configure `portalApiBaseUrl` com uma URL HTTPS, `portalGoogleWebClientId`
e `portalSumUpSandboxEnabled` em parâmetros locais de Gradle.

Depois de adicionar a instalação de SDK e wrapper oficial, execute:

```bash
cd android
./gradlew :app:assembleDebug
./gradlew :app:testDebugUnitTest
./gradlew :app:lintDebug
```

Estas tarefas Android **não foram executadas** na montagem deste pacote.
A base contém seis telas em Compose, mas homologação exige dispositivo/emulador.

## Acervos e direitos

O diretório `dados_reservados/` contém referências preliminares para revisão
**somente local**. O importador não permite inclusão automática sem confirmação
explícita e comprovante de direitos para o conteúdo a ser redistribuído.

## Publicação

Nunca enviar `dados_reservados/`, chaves, bases preenchidas, previews, logs,
backup ou dados pessoais ao GitHub. Fazer PR de backend antes do frontend,
com um arquivo/melhoria por commit, frase semântica de até 100 caracteres.
**Não realizar merge sem validação final do proprietário.**
