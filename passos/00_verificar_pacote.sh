#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
python3 - <<'PY2'
from pathlib import Path
import hashlib
root=Path('.'); lines=(root/'MANIFESTO_SHA256.txt').read_text().splitlines()
for line in lines:
  if not line.strip() or line.lstrip().startswith('#'):continue
  expected, path=line.split('  ',1)
  if not Path(path).is_file():raise SystemExit(f'AUSENTE: {path}')
  actual=hashlib.sha256(Path(path).read_bytes()).hexdigest()
  if expected!=actual:raise SystemExit(f'INTEGRIDADE INVALIDA: {path}')
print('OK: integridade de',len([x for x in lines if x.strip() and not x.lstrip().startswith('#')]),'arquivos')
PY2
python3 scripts/auditar_publicacao.py projeto
echo 'Pacote conferido. Nenhuma publicação foi realizada.'
