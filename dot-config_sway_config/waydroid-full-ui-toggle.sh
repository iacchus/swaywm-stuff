#!/usr/bin/env bash
set -euo pipefail

# Verifica se há janela da UI completa do Waydroid mapeada no Sway
if swaymsg -t get_tree | grep -q '"app_id": "Waydroid"'; then
    waydroid session stop
else
    waydroid show-full-ui &
fi
