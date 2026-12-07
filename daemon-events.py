#!/usr/bin/env python

import os
import threading
import i3ipc
from functions import show_tooltip2

SWAYSOCK = os.environ["SWAYSOCK"]
sway = i3ipc.Connection(socket_path=SWAYSOCK)

APP_ICONS = {
    "firefox": "",
    "librewolf": "",
    "chromium": "",
    "google-chrome": "",
    "brave-browser": "",
    "kitty": "",
    "foot": "",
    "alacritty": "",
    "wezterm": "",
    "code": "  ",
    "code-oss": "  ",
    "nvim": "",
    "thunar": "",
    "nemo": "",
    "nautilus": "",
    "discord": "",
    "vesktop": "",
    "telegram": "",
    "spotify": "",
    "mpv": "",
    "vlc": "  ",
    "obsidian": "  ",
    "zathura": "",
}

last_state = None
debounce_timer = None
lock = threading.Lock()


def get_app_icon(focused) -> str:
    app_id = (focused.app_id or focused.window_class or "").lower()
    for key, icon in APP_ICONS.items():
        if key in app_id:
            return icon
    return ""


def _trigger_tooltip(icon: str, title: str, screens: list[str]):
    #  show_tooltip2(title=title, icon=icon, screens=screens, duration=2.0)
    if title:
        show_tooltip2(title=title, icon=icon, screens=screens, duration="2s")


def on_window_event(sway, e):
    global last_state, debounce_timer

    # Ignora eventos de janelas que não estão focadas no momento
    if not e.container or not e.container.focused:
        return

    name = e.container.name
    if not name:
        return

    title = name if len(name) <= 50 else name[:47] + "..."
    icon = get_app_icon(e.container)

    current_state = (e.container.id, icon, title)
    if current_state == last_state:
        return
    last_state = current_state

    outputs = [o for o in sway.get_outputs() if o.active]
    screens = [str(i) for i in range(len(outputs))]

    with lock:
        if debounce_timer is not None:
            debounce_timer.cancel()
        debounce_timer = threading.Timer(
            0.15, _trigger_tooltip, args=[icon, title, screens]
        )
        debounce_timer.daemon = True
        debounce_timer.start()


sway.on(i3ipc.Event.WINDOW_FOCUS, on_window_event)
sway.on(i3ipc.Event.WINDOW_TITLE, on_window_event)
sway.main()
