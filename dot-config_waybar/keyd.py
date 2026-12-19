#!/usr/bin/env python3

import json
import subprocess
import sys

active_layers: list[str] = []

def emit() -> None:
    if not active_layers:
        payload = {
            "text": "󰌌 main",
            "class": "idle",
            "tooltip": "keyd: camada principal",
        }
    else:
        label = "+".join(active_layers)
        payload = {
            "text": f"󰌌 {label}",
            "class": "active",
            "tooltip": f"keyd camadas ativas: {label}",
        }
    print(json.dumps(payload), flush=True)

emit()

proc = subprocess.Popen(
    ["keyd", "listen"],
    stdout=subprocess.PIPE,
    text=True,
    bufsize=1,
)

try:
    for line in proc.stdout:
        token = line.strip().split()[0] if line.strip() else ""
        if not token:
            continue

        if token.startswith("/"):
            base = token[1:]
            active_layers = [] if base == "main" else [base]
            emit()
        elif token.startswith("+"):
            layer = token[1:]
            if layer not in active_layers:
                active_layers.append(layer)
            emit()
        elif token.startswith("-"):
            layer = token[1:]
            if layer in active_layers:
                active_layers.remove(layer)
            emit()
except KeyboardInterrupt:
    sys.exit(0)
