#!/bin/bash
# Usage: ./time_until.sh HH:MM

target="$1"
now=$(date +%s)
today_target=$(date -d "$target" +%s)

# If the target time has already passed today, assume it's for tomorrow
if [ "$today_target" -le "$now" ]; then
  today_target=$(date -d "tomorrow $target" +%s)
fi

echo $((today_target - now))
