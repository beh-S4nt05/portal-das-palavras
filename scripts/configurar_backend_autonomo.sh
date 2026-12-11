#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
BACK="$ROOT/projeto/backend"
PY=""
for name in python3.13 python3.12 python3.11 python3 python; do
  if command -v "$name" >/dev/null 2>&1 && "$name" -c 'import sys; raise SystemExit(not (sys.version_info >= (3,11)))' >/dev/null 2>&1; then
    PY="$(command -v "$name")"
    break
  fi
done
if [[ -z "$PY" ]]; then
  echo 'BLOQUEADO: Python 3.11 ou mais novo não encontrado; instalar sem alterar os testes.' >&2
  exit 4
fi
echo "Python selecionado: $($PY --version) em $PY"
VENV="$BACK/.venv-portal"
if [[ -x "$VENV/bin/python" ]] && ! "$VENV/bin/python" -c 'import sys; raise SystemExit(not (sys.version_info >= (3,11)))'; then
  echo 'Ambiente virtual existente incompatível. Não será sobrescrito.' >&2
  exit 5
fi
if [[ ! -x "$VENV/bin/python" ]]; then
  "$PY" -m venv "$VENV"
fi
"$VENV/bin/python" -m pip install -e "$BACK" -r "$BACK/requirements-dev.txt"
echo 'OK: backend instalado em modo editável no venv isolado.'
echo "Para testes: cd '$ROOT/projeto' && PYTHONPATH=.:backend backend/.venv-portal/bin/python -m pytest -q"
