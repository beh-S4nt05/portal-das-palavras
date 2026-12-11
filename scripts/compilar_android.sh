#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
PROJECT="$ROOT/projeto/android"
export ANDROID_HOME="${ANDROID_HOME:-${ANDROID_SDK_ROOT:-${HOME}/Android/Sdk}}"
if [[ ! -d "$ANDROID_HOME" && -d "${HOME}/Android/sdk" ]]; then export ANDROID_HOME="${HOME}/Android/sdk"; fi
if [[ ! -f "$ANDROID_HOME/platforms/android-36/android.jar" ]]; then echo 'SDK Android 36 ausente. Instale pelo SDK Manager.' >&2; exit 2; fi
cd "$PROJECT"
if [[ ! -f gradle/wrapper/gradle-wrapper.jar || ! -x ./gradlew ]]; then
    if ! command -v gradle >/dev/null; then
      echo 'Sem Gradle Wrapper. Instale Gradle 8.13, execute `gradle wrapper --gradle-version 8.13` nesta pasta e tente novamente.' >&2
      exit 2
    fi
    gradle wrapper --gradle-version 8.13
fi
./gradlew --version
./gradlew --stacktrace :domain:compileKotlin :data:assembleDebug :app:assembleDebug
APK="$PROJECT/app/build/outputs/apk/debug/app-debug.apk"
if [[ ! -f "$APK" ]]; then echo 'APK esperado não foi produzido' >&2; exit 1; fi
printf '\nAPK produzido: %s\n' "$APK"
