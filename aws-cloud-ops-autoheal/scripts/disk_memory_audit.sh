#!/usr/bin/env bash
set -euo pipefail

DISK_THRESHOLD="${DISK_THRESHOLD:-80}"
MEM_THRESHOLD="${MEM_THRESHOLD:-85}"

echo "=== Linux Host Health Audit ($(date -u +"%Y-%m-%dT%H:%M:%SZ")) ==="
echo "Hostname: $(hostname)"
echo "Uptime: $(uptime -p 2>/dev/null || uptime)"

echo "--- Filesystem Utilization ---"
df -hP | awk 'NR==1 || /^\/dev\// {print}'

HIGH_DISK="$(df -P | awk -v thr="$DISK_THRESHOLD" 'NR>1 && $1 ~ /^\/dev\// {gsub(/%/,"",$5); if ($5+0 >= thr) print $6 ":" $5 "%"}')"
if [[ -n "$HIGH_DISK" ]]; then
  echo "ALERT: High disk usage detected -> $HIGH_DISK"
else
  echo "OK: All mounted filesystems below ${DISK_THRESHOLD}%"
fi

echo "--- Memory Utilization ---"
MEM_USED_PCT="$(free | awk '/Mem:/ {printf "%.0f", ($3/$2)*100}')"
echo "Memory used: ${MEM_USED_PCT}%"
if [[ "$MEM_USED_PCT" -ge "$MEM_THRESHOLD" ]]; then
  echo "ALERT: Memory usage above ${MEM_THRESHOLD}%"
else
  echo "OK: Memory usage within threshold"
fi

echo "--- Zombie Processes ---"
ZOMBIES="$(ps aux | awk '$8 ~ /Z/ {count++} END {print count+0}')"
echo "Zombie process count: $ZOMBIES"
