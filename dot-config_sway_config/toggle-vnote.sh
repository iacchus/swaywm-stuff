#/usr/bin/env sh

swaymsg -t get_tree | grep -q "\"class\": \"VNote\"" && swaymsg "[class=\"VNote\"] kill" || vnote &         

