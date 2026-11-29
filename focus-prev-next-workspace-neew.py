#!/usr/bin/env python

#  import itertools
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
SCRATCHPAD_NAME = "__i3_scratch"
SCRATCHPAD_NAME2 = "scratchpad"


def get_next_empty_workspace(workspaces: list[int]):
    first = 1
    chosen = 0
    for number in range(first, 11):
        if number not in workspaces:
            chosen = number
            break
    return chosen


sway = i3ipc.Connection(socket_path=SWAYSOCK)

root = sway.get_tree()
descendants = root.descendants()

existing_workspaces = [int(workspace.name) for workspace in descendants
                       if workspace.type == "workspace"
                       and workspace.name != SCRATCHPAD_NAME
                       and workspace.name != SCRATCHPAD_NAME2]

existing_workspaces.sort()

focused_window = root.find_focused()
focused_workspace = focused_window.workspace()
workspace_name = int(focused_workspace.name)
num_of_containers_in_focused_workspace = len(focused_workspace.descendants())

workspaces = existing_workspaces * 2

if direction == "next":
    if workspace_name == existing_workspaces[-1] \
            and num_of_containers_in_focused_workspace > 0:
                to_workspace = existing_workspaces[-1] + 1
                prev_workspace = existing_workspaces[-1]
                next_workspace = workspaces[0]
                #  next_workspace = workspaces[-1] + 1
                #  next_workspace = existing_workspaces[-1] + 2
    elif workspace_name == existing_workspaces[-1] \
            and num_of_containers_in_focused_workspace == 0:
                to_workspace = existing_workspaces[0]
                prev_workspace = existing_workspaces[-1]
                #  next_workspace = existing_workspaces[1]
                #  next_workspace = get_next_empty_workspace(existing_workspaces)
                next_workspace = existing_workspaces[0]
    else:
        current_workspace_index = existing_workspaces.index(workspace_name)
        to_workspace = existing_workspaces[current_workspace_index+1]
        prev_workspace = existing_workspaces[current_workspace_index]
        #  next_workspace = existing_workspaces[current_workspace_index+2]
        #  next_workspace = existing_workspaces[current_workspace_index+2]
        next_workspace = get_next_empty_workspace(existing_workspaces)

elif direction == "prev":
    existing_workspaces.reverse()
    if workspace_name == existing_workspaces[-1] \
            and num_of_containers_in_focused_workspace > 0:
                to_workspace = existing_workspaces[0] + 1
                prev_workspace = existing_workspaces[0]
                #  next_workspace = existing_workspaces[0] + 2
                next_workspace = existing_workspaces[0] + 1
    else:
        current_workspace_index = existing_workspaces.index(workspace_name)
        to_workspace = existing_workspaces[current_workspace_index+1]
        prev_workspace = existing_workspaces[current_workspace_index]
        #  next_workspace = existing_workspaces[current_workspace_index+2]
        #  next_workspace = existing_workspaces[current_workspace_index-1]
        next_workspace = get_next_empty_workspace(existing_workspaces)


sway.command(f"workspace number {to_workspace}")

show_tooltip("<span foreground='#1793d1'></span>    focusing", f"{direction} workspace, {prev_workspace} &lt;&lt; <b>{to_workspace}</b> &gt;&gt; {next_workspace}")

exit(0)
