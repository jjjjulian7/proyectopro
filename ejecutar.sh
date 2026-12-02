#!/usr/bin/env bash
cd "$(dirname "$0")"

if [ ! -f "api_key.txt" ] && [ -z "$GEMINI_API_KEY" ]; then
    read -r -p "Pega tu API key de Gemini (o presiona Enter para continuar sin IA): " CLAVE_IA
    if [ -n "$CLAVE_IA" ]; then
        printf "%s\n" "$CLAVE_IA" > api_key.txt
    fi
fi

PYTHON_BIN="python3"
if ! command -v python3 >/dev/null 2>&1; then
    PYTHON_BIN="python"
fi

"$PYTHON_BIN" Main_admin.py &
sleep 2
"$PYTHON_BIN" Main_interfaz.py &
wait
