#!/usr/bin/env bash
# ==============================================================================
# Nagios Plugin: check_docker_container.sh
# Checks if specified Docker container is running and healthy
# Usage: ./check_docker_container.sh <container_name>
# Exit codes: 0 = OK, 1 = WARNING, 2 = CRITICAL
# ==============================================================================

CONTAINER="${1:-rag-agent-backend}"

if ! command -v docker &>/dev/null; then
    echo "UNKNOWN - Docker CLI not found on host"
    exit 3
fi

STATUS=$(docker inspect --format '{{.State.Status}}' "$CONTAINER" 2>/dev/null)
STATUS_EXIT=$?

if [ $STATUS_EXIT -ne 0 ] || [ -z "$STATUS" ]; then
    echo "CRITICAL - Container '$CONTAINER' does not exist or Docker daemon is unreachable"
    exit 2
fi

if [ "$STATUS" == "running" ]; then
    # Check if container has a health check configured
    HEALTH=$(docker inspect --format '{{if .State.Health}}{{.State.Health.Status}}{{else}}none{{end}}' "$CONTAINER" 2>/dev/null)
    if [ "$HEALTH" == "unhealthy" ]; then
        echo "CRITICAL - Container '$CONTAINER' is running but marked UNHEALTHY"
        exit 2
    elif [ "$HEALTH" == "starting" ]; then
        echo "WARNING - Container '$CONTAINER' is currently starting up"
        exit 1
    else
        UPTIME=$(docker inspect --format '{{.State.StartedAt}}' "$CONTAINER" 2>/dev/null | cut -d'.' -f1)
        echo "OK - Container '$CONTAINER' is running (Started: $UPTIME)"
        exit 0
    fi
elif [ "$STATUS" == "restarting" ]; then
    echo "WARNING - Container '$CONTAINER' is in restarting loop"
    exit 1
else
    echo "CRITICAL - Container '$CONTAINER' is not running (State: $STATUS)"
    exit 2
fi
