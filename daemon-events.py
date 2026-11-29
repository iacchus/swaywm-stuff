#!/usr/bin/env python

import os

import i3ipc

from functions import show_tooltip2

SWAYSOCK = os.environ['SWAYSOCK']
sway = i3ipc.Connection(socket_path=SWAYSOCK)

def on_window_focus(sway, e):
    focused = sway.get_tree().find_focused()
    print(focused.name)
    show_tooltip2(f"{focused.name}")
    #  show_tooltip(f"focusing", f"window {focused.name}")

sway.on(event=i3ipc.Event.WINDOW_FOCUS, handler=on_window_focus)

sway.main()
