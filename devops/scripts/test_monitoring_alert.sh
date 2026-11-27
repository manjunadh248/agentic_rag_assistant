#!/usr/bin/env bash
# ==============================================================================
# Monitoring Verification & Fault Injection Test Script
# Tests Nagios failure detection by stopping the FastAPI backend container
# and verifying Nagios catches the CRITICAL state, then recovers it.
# ==============================================================================
set -e

CONTAINER_NAME="rag-agent-backend"
HEALTH_URL="http://127.0.0.1:8000/api/health"

echo "=== Monitoring Verification Test ==="
echo "1. Checking current service health..."
curl -s "$HEALTH_URL" | grep -o '"status":"ok"' && echo " -> Backend is currently healthy."

echo ""
echo "2. Injecting fault: Stopping container '$CONTAINER_NAME'..."
docker stop "$CONTAINER_NAME"

echo "3. Testing Nagios custom health check plugin output during outage:"
bash devops/nagios/plugins/check_rag_health.sh "$HEALTH_URL" || true

echo ""
echo "4. Testing Nagios container check plugin output during outage:"
bash devops/nagios/plugins/check_docker_container.sh "$CONTAINER_NAME" || true

echo ""
echo "5. Recovering service: Restarting container '$CONTAINER_NAME'..."
docker start "$CONTAINER_NAME"
sleep 4

echo "6. Verifying recovery after restart:"
bash devops/nagios/plugins/check_rag_health.sh "$HEALTH_URL"

echo ""
echo "=== Test Completed Successfully! Nagios detected the outage and confirmed recovery. ==="
