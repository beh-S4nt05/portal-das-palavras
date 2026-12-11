#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
python3 scripts/auditar_publicacao.py projeto
python3 scripts/testar_achados.py
python3 scripts/testar_concorrencia_geracao.py
(cd projeto && PYTHONPATH=.:backend python3 -m pytest -q --disable-warnings)
if command -v kotlinc >/dev/null 2>&1; then
  bash scripts/testar_kotlin_sem_android.sh
else
  echo 'AVISO: Kotlin/JVM não executado pois kotlinc não está disponível.'
fi
python3 -m compileall -q projeto/backend/app
python3 - <<'PY'
from pathlib import Path
import yaml
root=Path('projeto')
contract=yaml.safe_load((root/'contracts/openapi.yaml').read_text())
assert contract.get('openapi', '').startswith('3.')
for p in ['/v1/wallet','/v1/generations/extra','/v1/purchases/checkout']:
    assert p in contract['paths'], p
workflow=yaml.safe_load((root/'.github/workflows/validacao.yml').read_text())
assert 'jobs' in workflow
print('Contrato OpenAPI e pipeline YAML: válidos')
PY
