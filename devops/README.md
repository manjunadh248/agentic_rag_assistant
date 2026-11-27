# Agentic RAG Assistant — Local DevOps Automation & Monitoring
## Terraform · Ansible · Nagios Core · Docker (Ubuntu 24.04 LTS / WSL2)

This repository provides an enterprise-grade, local DevOps automation workflow for the **EvidenceGraph Agentic RAG Assistant** without relying on paid cloud services. It uses:

1. **Terraform** — Declarative Infrastructure as Code (IaC) to provision local Docker networks, persistent state volumes, container images, and containers.
2. **Ansible** — Configuration management and deployment automation to ensure idempotent system setup, environment configuration, container deployment, and health verification.
3. **Nagios Core** — 24x7 infrastructure and application monitoring for host resources (CPU, RAM, Disk), Docker container lifecycle states, FastAPI backend health (`/api/health`), and React frontend availability (`:8080`).

---

## 🏗️ Architecture & Integration Workflow

```mermaid
flowchart TD
    subgraph Infrastructure_Provisioning ["1. Infrastructure Provisioning (Terraform)"]
        TF["Terraform (kreuzwerker/docker)"] -->|Creates| NET["Docker Bridge Network<br/>rag-assistant-network"]
        TF -->|Creates| VOL["Persistent State Volume<br/>rag-assistant-state"]
        TF -->|Deploys| BC["Backend Container<br/>rag-agent-backend :8000"]
        TF -->|Deploys| FC["Frontend Container<br/>rag-agent-frontend :8080"]
        VOL -.->|Mounts /app/state| BC
    end

    subgraph Config_Deployment ["2. Configuration & Deployment (Ansible)"]
        ANS["Ansible Engine (localhost)"] -->|Role 1: prereqs| PR["Verify Dependencies (curl, git)"]
        ANS -->|Role 2: docker_setup| DK["Validate Docker Daemon & Compose"]
        ANS -->|Role 3: app_deploy| DP["Deploy .env & Start Containers"]
        ANS -->|Role 4: health_check| HC["Verify HTTP 200 on /api/health"]
    end

    subgraph Continuous_Monitoring ["3. Continuous Monitoring (Nagios Core)"]
        NAG["Nagios Core 4.x (:8085)"] -->|Host Check| HOST["Host Machine (WSL2 / Ubuntu 24.04)"]
        NAG -->|Service Check: check_local_load| CPU["CPU Load (Warn: 5.0, Crit: 10.0)"]
        NAG -->|Service Check: check_memory.sh| MEM["RAM Usage (Warn: 80%, Crit: 90%)"]
        NAG -->|Service Check: check_local_disk| DISK["Root Disk Space (Warn: 20%, Crit: 10%)"]
        NAG -->|Service Check: check_docker_container.sh| C1["Backend Container Status"]
        NAG -->|Service Check: check_docker_container.sh| C2["Frontend Container Status"]
        NAG -->|Service Check: check_rag_health.sh| API["FastAPI /api/health Endpoint"]
        NAG -->|Service Check: check_frontend_status.sh| UI["Frontend HTTP :8080 Endpoint"]
    end

    Infrastructure_Provisioning --> Config_Deployment
    Config_Deployment --> Continuous_Monitoring
```

---

## 📁 Directory Structure

```text
devops/
├── docker-compose.yml              # All-in-one Compose (App + Nagios)
├── terraform/                      # Infrastructure as Code
│   ├── versions.tf                 # Terraform & Docker provider version constraints
│   ├── provider.tf                 # Docker provider socket definition
│   ├── variables.tf                # Configurable input variables
│   ├── terraform.tfvars            # Default variable assignments
│   ├── main.tf                     # Network, Volume, and Container resources
│   └── outputs.tf                  # Exposed endpoints and container IDs
├── ansible/                        # Configuration & Deployment Automation
│   ├── ansible.cfg                 # Ansible configuration (roles, inventory, sudo)
│   ├── inventory                   # Local host connection inventory
│   ├── group_vars/
│   │   └── all.yml                 # Global variables (ports, URLs, timeouts)
│   ├── playbooks/
│   │   ├── site.yml                # Master end-to-end playbook
│   │   └── deploy.yml              # Fast application rollout playbook
│   └── roles/
│       ├── prerequisites/          # Validates curl, git, package tools
│       ├── docker_setup/           # Asserts Docker service and compose status
│       ├── app_deploy/             # Injects .env and executes docker compose
│       └── health_check/           # Retries /api/health with JSON validation
├── nagios/                         # Infrastructure & Service Monitoring
│   ├── docker-compose.nagios.yml   # Instant Nagios container (:8085)
│   ├── configs/
│   │   ├── nagios.cfg              # Core configuration file
│   │   └── objects/
│   │       ├── commands.cfg        # Custom check command definitions
│   │       ├── contacts.cfg        # Alert recipients and email groups
│   │       ├── timeperiods.cfg     # 24x7 monitoring schedules
│   │       ├── hosts.cfg           # Host definitions (Host, Backend, Frontend)
│   │       └── services.cfg        # Service definitions (CPU, RAM, API, UI)
│   ├── plugins/                    # Custom monitoring scripts
│   │   ├── check_rag_health.sh     # Probes /api/health status, latency & doc count
│   │   ├── check_frontend_status.sh# Probes Frontend HTTP 200 and latency
│   │   ├── check_docker_container.sh# Inspects Docker state (running/unhealthy)
│   │   └── check_memory.sh         # Analyzes /proc/meminfo memory percentage
│   └── scripts/
│       └── install_nagios_ubuntu.sh# Automated native installer for Ubuntu 24.04
└── scripts/
    ├── run_all_devops.sh           # One-click deployment script
    └── test_monitoring_alert.sh    # Fault-injection and recovery verification test
```

---

## 🚀 Quickstart Guide (Ubuntu 24.04 on WSL2)

### Prerequisites

Open your Ubuntu 24.04 terminal in WSL2:

```bash
# Update package cache and install prerequisites
sudo apt-get update && sudo apt-get install -y curl git jq

# Verify Docker and Docker Compose
docker --version
docker compose version
```

Make sure your Google Gemini API key is configured:

```bash
cd /path/to/agentic_rag_assistant
cp .env.example .env
nano .env   # Set GOOGLE_API_KEY=your_gemini_api_key
```

---

### Step 1: Terraform Infrastructure Provisioning

Terraform manages the underlying Docker infrastructure declaratively.

```bash
cd devops/terraform

# 1. Initialize Terraform and download the kreuzwerker/docker provider
terraform init

# 2. Validate configuration syntax
terraform validate

# 3. Review the proposed infrastructure execution plan
terraform plan

# 4. Provision the Docker network, volume, and containers
terraform apply -auto-approve
```

#### What Terraform Does Line-by-Line:
- `docker_network.app_network`: Creates isolated bridge network `rag-assistant-network`.
- `docker_volume.state_volume`: Creates persistent volume `rag-assistant-state` mounted to `/app/state` inside the backend container. Even if the container is destroyed or rebuilt, ChromaDB vector vectors and SQLite memory are completely safe.
- `docker_container.backend`: Launches FastAPI on port `8000`, injecting environment variables.
- `docker_container.frontend`: Launches React 19 / Nginx reverse proxy on port `8080`.

#### Expected Outputs:
```text
Apply complete! Resources: 4 added, 0 changed, 0 destroyed.

Outputs:
backend_api_url     = "http://localhost:8000"
backend_health_url  = "http://localhost:8000/api/health"
frontend_url        = "http://localhost:8080"
docker_network_name = "rag-assistant-network"
docker_volume_name  = "rag-assistant-state"
```

---

### Step 2: Ansible Configuration & Deployment

Ansible ensures idempotent configuration, checks prerequisites, builds and deploys containers, and validates application health.

```bash
cd ../ansible

# Install Ansible if not already installed
sudo apt-get install -y ansible

# Run the master deployment playbook
ansible-playbook -i inventory playbooks/site.yml
```

#### Ansible Execution Output:
```text
PLAY [Deploy and Manage Agentic RAG Assistant Infrastructure] ******************

TASK [prerequisites : Verify package manager is available] ********************
ok: [localhost] => { "msg": "Checking system dependencies on Ubuntu 24.04" }

TASK [docker_setup : Check if Docker daemon is running] ************************
ok: [localhost]

TASK [app_deploy : Build and deploy containers using Docker Compose] ***********
changed: [localhost]

TASK [health_check : Wait for FastAPI backend health check to respond with 200 OK] 
ok: [localhost] => {
    "msg": [
        "Status: ok",
        "Fast Model: gemini-2.5-flash-lite",
        "Documents Indexed: 53",
        "Web Backend: duckduckgo"
    ]
}

TASK [health_check : Confirm full deployment success] **************************
ok: [localhost] => { "msg": "Deployment Successful! Frontend is live at http://127.0.0.1:8080 and Backend is live at http://127.0.0.1:8000/api/health." }

PLAY RECAP *********************************************************************
localhost                  : ok=9    changed=1    unreachable=0    failed=0
```

---

### Step 3: Nagios Core Monitoring Setup

You can run Nagios Core either as a turnkey container or natively on Ubuntu 24.04.

#### Option A: Docker Container (Instant & Recommended)
```bash
cd ../nagios
docker compose -f docker-compose.nagios.yml up -d
```
Access the Nagios Dashboard:
- **URL**: [http://localhost:8085](http://localhost:8085)
- **Username**: `nagiosadmin`
- **Password**: `nagiosadmin`

#### Option B: Native Ubuntu 24.04 Installation
```bash
cd ../nagios/scripts
chmod +x install_nagios_ubuntu.sh
./install_nagios_ubuntu.sh
```
Access Native Nagios:
- **URL**: `http://localhost/nagios`

---

## 🔍 Nagios Host Checks vs. Service Checks Explained

| Feature | Host Check | Service Check |
|---|---|---|
| **Purpose** | Determines whether the physical or virtual machine / container itself is reachable over the network (Layer 3/4). | Evaluates specific application functionality, ports, process states, or endpoints (Layer 7). |
| **Command** | Usually ICMP ping (`check_ping`) or TCP ping (`check-host-alive`). | HTTP probe (`check_rag_health.sh`), memory analysis (`check_memory.sh`), disk space (`check_disk`). |
| **State Output** | `UP`, `DOWN`, `UNREACHABLE` | `OK`, `WARNING`, `CRITICAL`, `UNKNOWN` |
| **Example in this Project** | `Host-Machine` is checked via ICMP ping to `127.0.0.1`. | `FastAPI RAG Health Endpoint` queries `GET /api/health` and verifies `"status":"ok"` and `<2.0s` latency. |

---

## 🧪 Testing Monitoring & Fault Injection

We provide a fault-injection verification script:

```bash
chmod +x devops/scripts/test_monitoring_alert.sh
./devops/scripts/test_monitoring_alert.sh
```

### What This Test Does:
1. Verifies that the FastAPI backend is currently `OK`.
2. Deliberately stops the `rag-agent-backend` container: `docker stop rag-agent-backend`.
3. Executes `check_rag_health.sh` &rarr; Returns **CRITICAL (Connection refused, Exit Code 2)**.
4. Executes `check_docker_container.sh` &rarr; Returns **CRITICAL (State: exited, Exit Code 2)**.
5. In the Nagios Web UI (`http://localhost:8085`), the service transitions from green `OK` to red `CRITICAL`.
6. Restarts the container: `docker start rag-agent-backend`.
7. Re-executes the check &rarr; Returns **OK (Exit Code 0)**, confirming automatic recovery!

---

## 🛠️ Troubleshooting Guide

| Issue | Cause | Fix |
|---|---|---|
| `Cannot connect to the Docker daemon` | Docker service not running inside WSL2 | Run `sudo service docker start` or start Docker Desktop. |
| `Bind for 0.0.0.0:8000 failed: port is already allocated` | Port 8000 is occupied by a previous process | Stop the process or change `backend_port` in `variables.tf` and `group_vars/all.yml`. |
| `Terraform: failed to create container: connection refused` | Wrong `docker_host` URI | Ensure `docker_host = "unix:///var/run/docker.sock"` in `terraform.tfvars`. |
| `Nagios: CRITICAL - Backend unreachable` | Backend container starting or `.env` missing | Wait 10 seconds for initial model and vector store loading. Check `docker logs rag-agent-backend`. |
| `HTTP 401 Unauthorized on /nagios` | Apache htpasswd credentials incorrect | Reset password: `sudo htpasswd -b -c /usr/local/nagios/etc/htpasswd.users nagiosadmin nagiosadmin`. |
