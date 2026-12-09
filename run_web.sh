#!/usr/bin/env bash
set -euo pipefail

DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$DIR"

if [ -x "$DIR/.venv/bin/uvicorn" ]; then
    exec "$DIR/.venv/bin/uvicorn" web_server:app --host 127.0.0.1 --port 8000 "$@"
else
    echo "Entorno virtual no encontrado en $DIR/.venv. Ejecuta primero la instalacion."
    exit 1
fi
