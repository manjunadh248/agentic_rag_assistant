#!/usr/bin/env bash
# ==============================================================================
# One-Click End-to-End DevOps Automation Script
# Executes:
#   Step 1: Terraform Infrastructure Provisioning
#   Step 2: Ansible Configuration & Deployment Verification
#   Step 3: Nagios Continuous Monitoring Startup
# ==============================================================================
set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
DEVOPS_ROOT="$(dirname "$SCRIPT_DIR")"
PROJECT_ROOT="$(dirname "$DEVOPS_ROOT")"

echo "=================================================================="
echo " Starting Full DevOps Workflow for Agentic RAG Assistant"
echo " (Terraform + Ansible + Nagios on Ubuntu 24.04 / WSL2)"
echo "=================================================================="

# Check Docker
if ! docker info >/dev/null 2>&1; then
    echo "ERROR: Docker is not running. Please start Docker service."
    exit 1
fi

# Step 1: Terraform Execution
echo ""
echo ">>> STEP 1: Provisioning Infrastructure with Terraform <<<"
cd "$DEVOPS_ROOT/terraform"
terraform init
terraform validate
terraform apply -auto-approve

echo "[OK] Terraform infrastructure provisioned successfully."

# Step 2: Ansible Configuration & Health Checks
echo ""
echo ">>> STEP 2: Running Ansible Deployment & Verification Playbook <<<"
cd "$DEVOPS_ROOT/ansible"
ansible-playbook -i inventory playbooks/site.yml

echo "[OK] Ansible configuration and health checks passed."

# Step 3: Nagios Monitoring Launch
echo ""
echo ">>> STEP 3: Starting Nagios Core Monitoring Service <<<"
cd "$DEVOPS_ROOT/nagios"
docker compose -f docker-compose.nagios.yml up -d

echo "[OK] Nagios Core monitoring active on http://localhost:8085"

echo ""
echo "=================================================================="
echo " All Services Operational!"
echo " - React Frontend:   http://localhost:8080"
echo " - FastAPI Backend:  http://localhost:8000"
echo " - API Health Check: http://localhost:8000/api/health"
echo " - Nagios Dashboard: http://localhost:8085 (User: nagiosadmin / Pass: nagiosadmin)"
echo "=================================================================="
