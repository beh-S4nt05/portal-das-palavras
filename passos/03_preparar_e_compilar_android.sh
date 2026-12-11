#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
echo 'ATENÇÃO: o próximo comando poderá baixar a distribuição Gradle, se ausente.'
bash scripts/preparar_gradle.sh
bash scripts/compilar_android.sh
