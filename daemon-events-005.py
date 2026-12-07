#!/usr/bin/env python

import os
import threading
import i3ipc
from functions import hide_tooltip2, show_tooltip2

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
    "nvim": "",
    "thunar": "",
    "nemo": "",
    "nautilus": "",
    "discord": "",
    "vesktop": "",
    "telegram": "",
    "spotify": "",
    "mpv": "",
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


def _get_active_screens(conn) -> list[str]:
    outputs = [o for o in conn.get_outputs() if o.active]
    return [str(i) for i in range(len(outputs))]


def _extract_focused_state(conn) -> tuple:
    """Return ('window', id, icon, title) when a window is focused, or ('empty',) otherwise."""
    focused = conn.get_tree().find_focused()
    if not focused or focused.type not in ("con", "floating_con") or focused.nodes:
        return ("empty",)

    raw_name = focused.name or ""
    name = " ".join(raw_name.split())
    if not name:
        name = (focused.app_id or focused.window_class or "").strip()
    if not name:
        return ("empty",)

    title = name if len(name) <= 50 else name[:47] + "..."
    icon = get_app_icon(focused)
    return ("window", focused.id, icon, title)


def _apply_state(state: tuple, screens: list[str], open_windows: bool = True) -> None:
    if state[0] == "window":
        _, _, icon, title = state
        show_tooltip2(
            title=title,
            icon=icon,
            screens=screens,
            duration=2.0,
            open_windows=open_windows,
        )
    else:
        hide_tooltip2()


def _schedule_sync(conn) -> None:
    global last_state, debounce_timer

    state = _extract_focused_state(conn)
    if state == last_state:
        return
    last_state = state

    screens = _get_active_screens(conn) if state[0] == "window" else []

    with lock:
        if debounce_timer is not None:
            debounce_timer.cancel()
        debounce_timer = threading.Timer(
            0.15, _apply_state, args=[state, screens, True]
        )
        debounce_timer.daemon = True
        debounce_timer.start()


def on_window_title(conn, e):
    if not e.container or not e.container.focused:
        return
    _schedule_sync(conn)


def on_focus_change(conn, e):
    _schedule_sync(conn)


def sync_initial_state(conn) -> None:
    global last_state
    state = _extract_focused_state(conn)
    last_state = state
    screens = _get_active_screens(conn) if state[0] == "window" else []
    _apply_state(state, screens, open_windows=False)


sync_initial_state(sway)

sway.on(i3ipc.Event.WINDOW_FOCUS, on_focus_change)
sway.on(i3ipc.Event.WINDOW_TITLE, on_window_title)
sway.on(i3ipc.Event.WINDOW_CLOSE, on_focus_change)
sway.on(i3ipc.Event.WINDOW_MOVE, on_focus_change)
sway.on(i3ipc.Event.WORKSPACE_FOCUS, on_focus_change)
sway.main()
