#!/usr/bin/env python

#!/home/iacchus/.venv/bin/python


import itertools
import os
#  import subprocess
import sys

import i3ipc

from functions import show_tooltip

argc = len(sys.argv)

if argc == 2 and sys.argv[1] in ("prev", "next"):
    direction = sys.argv[1]
else:
    print(f"usage: {sys.argv[0]} <prev|next>")
    exit(1)

SWAYSOCK = os.environ['SWAYSOCK']

sway = i3ipc.Connection(socket_path=SWAYSOCK)

root = sway.get_tree()

focused = root.find_focused()
windows = root.descendants()

focused_id = focused.id

#  window_id_list = [window.id for window in windows
#                    if window.type in ("con", "floating_con")]

window_id_title_list = [(window.id, window.name) for window in windows
                  if window.type in ("con", "floating_con")]
#  window_id_title_list = [(window.id, window.app_id) for window in windows
#                    if window.type in ("con", "floating_con")]

if direction == "prev":
    #  window_id_list.reverse()
    window_id_title_list.reverse()

#  window_gen = itertools.cycle(window_id_list)
#  window_gen = itertools.cycle(window_id_title_list)

#  num_of_windows = len(window_id_list)
#  all_windows = window_id_list * 2

all_windows_attrs = window_id_title_list * 2

#  index = 0

#  for idx, window_id in enumerate(all_windows):
#      if window_id == focused_id:
#          index = idx + 1
#          break

index2 = 0
for idx, window_attrs in enumerate(all_windows_attrs):
    if window_attrs[0] == focused_id:
        index2 = idx + 1
        break

#  focus_to_id = all_windows[index]

focus_to_id = all_windows_attrs[index2][0]
focus_to_title = all_windows_attrs[index2][1]

sway.command(f"[con_id={focus_to_id}] focus")
show_tooltip("<span foreground='#1793d1'></span>    focusing", f"{direction} window, <b>{focus_to_title}</b>")

exit(0)
