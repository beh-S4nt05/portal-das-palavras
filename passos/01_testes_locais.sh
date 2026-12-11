#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
echo 'Etapa 01: testes unitários, funcionais, integração e Kotlin/JVM'
bash scripts/validar_handoff.sh
