#!/usr/bin/env python

import os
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

def get_app_icon(focused) -> str:
    app_id = (focused.app_id or focused.window_class or "").lower()
    for key, icon in APP_ICONS.items():
        if key in app_id:
            return icon
    return ""  # Ícone padrão para apps não listados


def on_window_focus(sway, e):
    tree = sway.get_tree()
    focused = tree.find_focused()
    if not focused or not focused.name:
        return

    title = focused.name
    if len(title) > 50:
        title = title[:47] + "..."

    icon = get_app_icon(focused)

    # Pega os índices de todos os monitores ativos (ex: ["0", "1"])
    outputs = [o for o in sway.get_outputs() if o.active]
    screens = [str(i) for i in range(len(outputs))]

    show_tooltip2(title=title, icon=icon, screens=screens)


sway.on(event=i3ipc.Event.WINDOW_FOCUS, handler=on_window_focus)
sway.main()
