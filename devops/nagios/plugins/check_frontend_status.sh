#!/usr/bin/env bash
# ==============================================================================
# Nagios Plugin: check_frontend_status.sh
# Verifies React 19 Frontend HTTP Availability and response latency
# Exit codes: 0 = OK, 1 = WARNING, 2 = CRITICAL, 3 = UNKNOWN
# ==============================================================================

URL="${1:-http://127.0.0.1:8080}"
WARN_TIME="${2:-1.5}"
CRIT_TIME="${3:-3.0}"

RESPONSE=$(curl -s -o /dev/null -w "%{http_code}\n%{time_total}" --connect-timeout 4 "$URL" 2>/dev/null)
CURL_STATUS=$?

if [ $CURL_STATUS -ne 0 ]; then
    echo "CRITICAL - Frontend UI unreachable at $URL (Connection refused or timeout)"
    exit 2
fi

HTTP_CODE=$(echo "$RESPONSE" | head -n 1)
TIME_TOTAL=$(echo "$RESPONSE" | tail -n 1)

if [ "$HTTP_CODE" -ne 200 ]; then
    echo "CRITICAL - Frontend returned HTTP $HTTP_CODE | latency=${TIME_TOTAL}s"
    exit 2
fi

IS_CRIT=$(awk -v t="$TIME_TOTAL" -v c="$CRIT_TIME" 'BEGIN {print (t > c) ? 1 : 0}')
IS_WARN=$(awk -v t="$TIME_TOTAL" -v w="$WARN_TIME" 'BEGIN {print (t > w) ? 1 : 0}')

if [ "$IS_CRIT" -eq 1 ]; then
    echo "CRITICAL - Frontend latency ${TIME_TOTAL}s exceeds critical threshold ${CRIT_TIME}s | latency=${TIME_TOTAL}s"
    exit 2
elif [ "$IS_WARN" -eq 1 ]; then
    echo "WARNING - Frontend latency ${TIME_TOTAL}s exceeds warning threshold ${WARN_TIME}s | latency=${TIME_TOTAL}s"
    exit 1
else
    echo "OK - Frontend UI is online (HTTP 200, response time: ${TIME_TOTAL}s) | latency=${TIME_TOTAL}s"
    exit 0
fi
