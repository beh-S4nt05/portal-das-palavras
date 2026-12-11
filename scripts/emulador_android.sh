#!/usr/bin/env bash
set -euo pipefail
export ANDROID_HOME="${ANDROID_HOME:-${ANDROID_SDK_ROOT:-${HOME}/Android/Sdk}}"
export PATH="$ANDROID_HOME/emulator:$ANDROID_HOME/platform-tools:$ANDROID_HOME/cmdline-tools/latest/bin:$PATH"
AVD="PortalPixel_API36"
if ! command -v sdkmanager >/dev/null || ! command -v emulator >/dev/null; then
  echo 'Instale Android SDK Command-line Tools e Android Emulator pelo SDK Manager.' >&2; exit 2
fi
if [[ ! -d "$ANDROID_HOME/system-images/android-36/google_apis/x86_64" ]]; then
  echo 'Instale pelo SDK Manager: system-images;android-36;google_apis;x86_64' >&2; exit 2
fi
if ! emulator -list-avds | grep -Fxq "$AVD"; then
    echo 'Criando AVD de testes do Portal...'
    printf 'no\n' | avdmanager create avd -n "$AVD" -k 'system-images;android-36;google_apis;x86_64' -d pixel_6
fi
emulator -avd "$AVD" -no-snapshot -no-boot-anim
