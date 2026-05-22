#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
VENV_PYTHON="$SCRIPT_DIR/.venv/bin/python"

if [ ! -x "$VENV_PYTHON" ]; then
  echo "[.venv nao encontrada]"
  echo "Crie o ambiente com:"
  echo "  python3.12 -m venv .venv"
  exit 1
fi

exec "$VENV_PYTHON" "$SCRIPT_DIR/split_pdfs.py" "$@"
