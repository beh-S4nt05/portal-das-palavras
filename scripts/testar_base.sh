#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT/projeto"
PYTHONPATH=.:backend python3 -m pytest -q --disable-warnings
