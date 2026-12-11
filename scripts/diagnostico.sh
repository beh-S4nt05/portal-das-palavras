#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
ANDROID_PROJECT="$ROOT/projeto/android"
SDK="${ANDROID_HOME:-${ANDROID_SDK_ROOT:-${HOME}/Android/Sdk}}"
if [[ ! -d "$SDK" && -d "${HOME}/Android/sdk" ]]; then SDK="${HOME}/Android/sdk"; fi
export PATH="$SDK/platform-tools:$SDK/emulator:$SDK/cmdline-tools/latest/bin:$PATH"
ok=1
check(){ if command -v "$1" >/dev/null 2>&1; then printf 'OK       %-16s %s\n' "$1" "$(command -v "$1")"; else printf 'AUSENTE  %-16s\n' "$1"; ok=0; fi; }
echo '=== Portal das Palavras — diagnóstico de Android ==='
check java
check python3
check adb
check emulator
if [[ -f "$SDK/platforms/android-36/android.jar" ]]; then echo "OK       SDK Android 36: $SDK"; else echo "AUSENTE  SDK Android 36: $SDK"; ok=0; fi
if [[ -f "$ANDROID_PROJECT/gradle/wrapper/gradle-wrapper.jar" ]]; then echo 'OK       Gradle Wrapper JAR'; else echo 'AUSENTE  Gradle Wrapper JAR (execute gradle wrapper --gradle-version 8.13)'; ok=0; fi
if [[ -x "$ANDROID_PROJECT/gradlew" ]]; then echo 'OK       ./gradlew'; else echo 'AUSENTE  ./gradlew'; ok=0; fi
if [[ -e /dev/kvm ]]; then echo 'KVM disponível'; else echo 'Sem /dev/kvm; emulador poderá usar aceleração por software, mais lenta'; fi
if [[ "$ok" -eq 0 ]]; then printf '\nFaltam componentes para compilar ou emular o APK.\n'; exit 2; fi
printf '\nPré-requisitos encontrados.\n'
