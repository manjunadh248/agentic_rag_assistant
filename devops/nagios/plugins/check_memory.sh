#!/usr/bin/env bash
# ==============================================================================
# Nagios Plugin: check_memory.sh
# Portable memory usage check for Linux / WSL2
# Usage: ./check_memory.sh <warn_percent> <crit_percent>
# ==============================================================================

WARN="${1:-80}"
CRIT="${2:-90}"

if [ ! -f /proc/meminfo ]; then
    echo "UNKNOWN - /proc/meminfo not accessible"
    exit 3
fi

TOTAL=$(awk '/MemTotal/ {print $2}' /proc/meminfo)
AVAILABLE=$(awk '/MemAvailable/ {print $2}' /proc/meminfo)

if [ -z "$AVAILABLE" ]; then
    FREE=$(awk '/MemFree/ {print $2}' /proc/meminfo)
    BUFFERS=$(awk '/Buffers/ {print $2}' /proc/meminfo)
    CACHED=$(awk '/^Cached/ {print $2}' /proc/meminfo)
    AVAILABLE=$(( FREE + BUFFERS + CACHED ))
fi

USED=$(( TOTAL - AVAILABLE ))
USED_PCT=$(( (USED * 100) / TOTAL ))

TOTAL_MB=$(( TOTAL / 1024 ))
USED_MB=$(( USED / 1024 ))

PERF="used=${USED_MB}MB;${TOTAL_MB};$(( (TOTAL_MB*WARN)/100 ));$(( (TOTAL_MB*CRIT)/100 ))"

if [ "$USED_PCT" -ge "$CRIT" ]; then
    echo "CRITICAL - Memory usage at ${USED_PCT}% (${USED_MB}MB of ${TOTAL_MB}MB) | $PERF"
    exit 2
elif [ "$USED_PCT" -ge "$WARN" ]; then
    echo "WARNING - Memory usage at ${USED_PCT}% (${USED_MB}MB of ${TOTAL_MB}MB) | $PERF"
    exit 1
else
    echo "OK - Memory usage at ${USED_PCT}% (${USED_MB}MB of ${TOTAL_MB}MB) | $PERF"
    exit 0
fi
