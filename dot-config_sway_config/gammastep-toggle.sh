#!/usr/bin/env bash

# We use a temporary file to remember the state
STATE_FILE="/tmp/gammastep_is_on"

if [ -f "$STATE_FILE" ]; then
    # If the file exists, it means it is ON. We need to turn it OFF.
    gammastep -x
    
    # Delete the memory file
    rm "$STATE_FILE"
    
    # Send notification
    notify-send "Gammastep" "Turned OFF"
else
    # If the file does NOT exist, it means it is OFF. We need to turn it ON.
    
    # Reset first just in case you stacked the color previously
    gammastep -x
    sleep 0.2
    
    gammastep -O 2750 &
    
    # Create the memory file
    touch "$STATE_FILE"
    
    # Send notification
    notify-send "Gammastep" "Turned ON (2750K)"
fi
