#!/usr/bin/env bash
set -euo pipefail

LAPTOP="eDP-1"
TABLET="HAT Kamvas 13 0xF000000E"
MIRROR_WS="110"
PID_FILE="/tmp/wl-mirror-tablet.pid"
PREV_WS_FILE="/tmp/wl-mirror-tablet-prev-ws"

if [[ -f "$PID_FILE" ]] && kill -0 "$(cat "$PID_FILE")" 2>/dev/null; then
    kill "$(cat "$PID_FILE")" 2>/dev/null || true
    rm -f "$PID_FILE"

    PREV_WS="$(cat "$PREV_WS_FILE" 2>/dev/null || true)"
    rm -f "$PREV_WS_FILE"

    swaymsg "
        input \"0:0:OpenTabletDriver_Virtual_Artist_Tablet\" map_to_output \"$TABLET\";
        input \"0:0:OpenTabletDriver_Virtual_Tablet\" map_to_output \"$TABLET\";
        input \"*:Kamvas-Virtual-Tablet-Passthrough\" map_to_output \"$TABLET\";
        input type:tablet_tool map_to_output \"$TABLET\";
        focus output \"$TABLET\"
    " >/dev/null

    if [[ -n "$PREV_WS" && "$PREV_WS" != "$MIRROR_WS" ]]; then
        swaymsg "workspace \"$PREV_WS\"" >/dev/null
    else
        swaymsg "workspace prev_on_output" >/dev/null
    fi
    # Para sempre voltar direto ao workspace 101 em vez do último workspace, comente o bloco if/else acima e use:
    # swaymsg "workspace 101" >/dev/null

    # notify-send -t 1500 "Kamvas Mirror" "OFF (caneta na Kamvas)"
    notify-send "Kamvas Mirror" "OFF (caneta na Kamvas)"
    eww update mirror_tablet_on=false
    eww open tooltip_right --screen 0 --duration 3s 
    eww open tooltip_right --screen 1 --duration 3s 
else
    # CURRENT_TABLET_WS="$(
    #     swaymsg -t get_outputs -r | python3 -c \
    #     'import json, sys; outs = json.load(sys.stdin); print(next((o.get("current_workspace", "") for o in outs if o.get("name") == sys.argv[5]), ""))' \
    #     "$TABLET"
    # )"
    CURRENT_TABLET_WS="$(
        swaymsg -t get_outputs -r | TARGET_OUTPUT="$TABLET" python3 -c \
        'import json, os, sys; outs = json.load(sys.stdin); print(next(((o.get("current_workspace") or "") for o in outs if o.get("name") == os.environ["TARGET_OUTPUT"]), ""))'
    )"
    printf '%s' "$CURRENT_TABLET_WS" > "$PREV_WS_FILE"

    swaymsg "workspace $MIRROR_WS" >/dev/null
    wl-mirror "$LAPTOP" >/dev/null 2>&1 &
    MIRROR_PID=$!
    echo "$MIRROR_PID" > "$PID_FILE"

    for _ in {1..20}; do
        if swaymsg "[pid=$MIRROR_PID] move container to workspace $MIRROR_WS, fullscreen enable" >/dev/null 2>&1; then
            break
        fi
        sleep 0.05
    done

    swaymsg "
        input \"0:0:OpenTabletDriver_Virtual_Artist_Tablet\" map_to_output \"$LAPTOP\";
        input \"0:0:OpenTabletDriver_Virtual_Tablet\" map_to_output \"$LAPTOP\";
        input \"*:Kamvas-Virtual-Tablet-Passthrough\" map_to_output \"$LAPTOP\";
        input type:tablet_tool map_to_output \"$LAPTOP\";
        focus output \"$LAPTOP\"
    " >/dev/null
    notify-send "Kamvas Mirror" "ON (espelhando $LAPTOP no ws $MIRROR_WS)"
    eww update mirror_tablet_on=true
    eww open tooltip_right --screen 0 --duration 3s 
    eww open tooltip_right --screen 1 --duration 3s 
fi
