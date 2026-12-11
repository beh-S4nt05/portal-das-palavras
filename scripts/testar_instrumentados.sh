#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT/projeto/android"
if [[ ! -x ./gradlew ]]; then echo 'Gradle Wrapper ausente. Execute scripts/preparar_gradle.sh' >&2; exit 2; fi
if ! command -v adb >/dev/null; then export ANDROID_HOME="${ANDROID_HOME:-${HOME}/Android/Sdk}"; export PATH="$ANDROID_HOME/platform-tools:$PATH"; fi
adb devices
if ! adb devices | awk 'NR>1 && $2=="device" {found=1} END {exit !found}'; then
 echo 'Nenhum dispositivo Android conectado e pronto' >&2; exit 2
fi
./gradlew --stacktrace :app:connectedDebugAndroidTest
