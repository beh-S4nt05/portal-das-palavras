#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
python3 scripts/auditar_publicacao.py projeto
python3 - <<'PY2'
from pathlib import Path
p=Path('projeto/contracts/openapi.yaml')
assert p.exists(), 'OpenAPI ausente'
assert Path('projeto/backend/app').is_dir(), 'Backend ausente'
assert Path('projeto/android').is_dir(), 'Android ausente'
print('Contratos e módulos presentes. REVISAO HUMANA DE DIFF E LICENCAS AINDA OBRIGATORIA.')
PY2
printf '%s
' 'Nenhum push, merge, cobrança ou deploy foi executado.'
