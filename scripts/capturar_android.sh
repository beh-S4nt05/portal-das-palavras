#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
export ANDROID_HOME="${ANDROID_HOME:-${ANDROID_SDK_ROOT:-${HOME}/Android/Sdk}}"
export PATH="$ANDROID_HOME/platform-tools:$PATH"
if ! command -v adb >/dev/null; then echo 'ADB ausente' >&2; exit 2; fi
adb wait-for-device
if [[ "${1:-}" == '--instalar' ]]; then
  APK="$ROOT/projeto/android/app/build/outputs/apk/debug/app-debug.apk"
  [[ -f "$APK" ]] || { echo 'APK não encontrado. Compile antes.' >&2; exit 2; }
  adb install -r "$APK"
  adb shell am start -n br.com.portaldaspalavras/.MainActivity
fi
mkdir -p "$ROOT/capturas_android"
for nome in Inicio Biblia Hinarios Leitura Favoritos Anotacoes ModalCreditos; do
  echo "No emulador, abra: $nome"
  read -rp 'Pressione ENTER para capturar (ou digite p para pular): ' resposta
  if [[ "$resposta" == 'p' ]]; then continue; fi
  adb exec-out screencap -p > "$ROOT/capturas_android/${nome}.png"
  echo "Salvo em capturas_android/${nome}.png"
done
