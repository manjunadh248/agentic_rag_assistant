#!/usr/bin/env bash
# ==============================================================================
# Nagios Plugin: check_rag_health.sh
# Verifies FastAPI /api/health endpoint:
#  - HTTP 200 response
#  - JSON "status": "ok"
#  - Documents indexed count
# Exit codes: 0 = OK, 1 = WARNING, 2 = CRITICAL, 3 = UNKNOWN
# ==============================================================================

URL="${1:-http://127.0.0.1:8000/api/health}"
WARN_TIME="${2:-2.0}"
CRIT_TIME="${3:-5.0}"

# Perform HTTP request and record response time and content
START_TIME=$(date +%s.%N)
RESPONSE=$(curl -s -w "\n%{http_code}\n%{time_total}" --connect-timeout 5 "$URL" 2>/dev/null)
CURL_STATUS=$?

if [ $CURL_STATUS -ne 0 ] || [ -z "$RESPONSE" ]; then
    echo "CRITICAL - Backend unreachable at $URL (Connection failed)"
    exit 2
fi

BODY=$(echo "$RESPONSE" | sed '$d' | sed '$d')
HTTP_CODE=$(echo "$RESPONSE" | tail -n 2 | head -n 1)
TIME_TOTAL=$(echo "$RESPONSE" | tail -n 1)

if [ "$HTTP_CODE" -ne 200 ]; then
    echo "CRITICAL - HTTP status code $HTTP_CODE from $URL | latency=${TIME_TOTAL}s"
    exit 2
fi

# Check JSON status field
STATUS_OK=$(echo "$BODY" | grep -o '"status"[[:space:]]*:[[:space:]]*"ok"')
DOC_COUNT=$(echo "$BODY" | grep -o '"documents_indexed"[[:space:]]*:[[:space:]]*[0-9]*' | awk -F: '{print $2}' | tr -d ' ')

if [ -z "$STATUS_OK" ]; then
    echo "CRITICAL - Health check returned non-ok status: $BODY | latency=${TIME_TOTAL}s"
    exit 2
fi

# Compare latency thresholds using awk for floating point comparison
IS_CRIT=$(awk -v t="$TIME_TOTAL" -v c="$CRIT_TIME" 'BEGIN {print (t > c) ? 1 : 0}')
IS_WARN=$(awk -v t="$TIME_TOTAL" -v w="$WARN_TIME" 'BEGIN {print (t > w) ? 1 : 0}')

DOCS_DISPLAY="${DOC_COUNT:-0}"

if [ "$IS_CRIT" -eq 1 ]; then
    echo "CRITICAL - High response latency ${TIME_TOTAL}s (threshold ${CRIT_TIME}s) - Docs: $DOCS_DISPLAY | latency=${TIME_TOTAL}s"
    exit 2
elif [ "$IS_WARN" -eq 1 ]; then
    echo "WARNING - Moderate latency ${TIME_TOTAL}s (threshold ${WARN_TIME}s) - Docs: $DOCS_DISPLAY | latency=${TIME_TOTAL}s"
    exit 1
else
    echo "OK - FastAPI Agent Healthy, $DOCS_DISPLAY documents indexed (latency: ${TIME_TOTAL}s) | latency=${TIME_TOTAL}s"
    exit 0
fi
