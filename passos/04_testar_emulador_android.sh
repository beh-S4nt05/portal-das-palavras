#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
echo 'Mantenha o emulador ou aparelho conectado e desbloqueado.'
bash scripts/testar_instrumentados.sh
bash scripts/capturar_android.sh --instalar
