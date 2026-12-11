#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
command -v kotlinc >/dev/null || { echo 'Kotlinc indisponível: precisa do compilador JVM'; exit 2; }
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT
kotlinc "$ROOT/projeto/android/domain/src/main/kotlin/br/com/portaldaspalavras/domain/LeituraLimitada.kt" \
  "$ROOT/projeto/tests/TesteLeituraLimitada.kt" -include-runtime -d "$TMP/teste.jar"
java -jar "$TMP/teste.jar"
