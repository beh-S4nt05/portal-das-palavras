#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
PROJECT="$ROOT/projeto/android"
cd "$PROJECT"
if [[ -f gradle/wrapper/gradle-wrapper.jar && -x ./gradlew ]]; then
 echo 'Gradle Wrapper já está presente.'; exit 0
fi
if command -v gradle >/dev/null 2>&1; then
 echo 'Gerando Gradle Wrapper com Gradle instalado'; gradle wrapper --gradle-version 8.13
 exit 0
fi
CACHE="$ROOT/.gradle-bootstrap"
mkdir -p "$CACHE"
URL='https://services.gradle.org/distributions/gradle-8.13-bin.zip'
if ! command -v curl >/dev/null || ! command -v unzip >/dev/null; then
 echo 'Instale curl e unzip para preparar o Gradle Wrapper.' >&2; exit 2
fi
if [[ ! -f "$CACHE/gradle-8.13-bin.zip" ]]; then
 echo 'Baixando distribuição Gradle 8.13 para gerar o Wrapper (requer internet)...'
 curl -fSL --retry 2 "$URL" -o "$CACHE/gradle-8.13-bin.zip"
fi
curl -fSL --retry 2 "$URL.sha256" -o "$CACHE/gradle-8.13-bin.zip.sha256"
( cd "$CACHE"; echo "$(cat gradle-8.13-bin.zip.sha256)  gradle-8.13-bin.zip" | sha256sum -c - )
if [[ ! -x "$CACHE/gradle-8.13/bin/gradle" ]]; then
 unzip -q "$CACHE/gradle-8.13-bin.zip" -d "$CACHE"
fi
"$CACHE/gradle-8.13/bin/gradle" wrapper --gradle-version 8.13
printf 'Gradle Wrapper gerado. Agora execute: ./scripts/compilar_android.sh\n'
