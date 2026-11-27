# EvidenceGraph Agentic RAG — DevOps Complete TelEnglish Guide
## Terraform, Ansible & Nagios Core Explained in Simple TelEnglish (College Level)

Ee document lo mana **Agentic RAG Assistant** ki DevOps automation (Terraform, Ansible, Nagios Core) ela chesamu, prathi tool enduku vaadam, code loni prathi line meaning enti, and terminal lo ye commands ivvalo crystal-clear ga explain cheyabadindi.

---

## 1. DevOps Ante Enti? (What is DevOps?)

- **English Definition**: DevOps is a set of practices, tools, and a cultural philosophy that automates and integrates the processes between software development (Dev) and IT operations (Ops) to build, test, and release software faster and more reliably.
- **TelEnglish Explanation**: Manam code raste adi "Development". Aa code ni server lo deploy chesi, 24/7 run ayyela chudadam "Operations". Patha rojullo Dev team code rasi Ops team ki ichedi, Ops team lo manual ga setup chesetappudu "na system lo pani chesindi, server lo pani cheyatledu" ani godavalu vachhedi. Ee gap ni bridge chesi, infrastructure ni code laga marchi (IaC), deployment ni automatic ga chesi, eppudaina problem vasthe alert pampinche system ye **DevOps**.

---

## 2. Mana DevOps Architecture Lo 3 Pillars (Core Tools)

Mana project lo 3 main tools vaduthunnam:

| Tool | Role | TelEnglish lo Concept |
|---|---|---|
| **1. Terraform** | Infrastructure Provisioning (IaC) | "Building kattadam" — Network, Volume, Containers create chestundi. |
| **2. Ansible** | Configuration Management & Deployment | "Interior decoration & setup" — Dependencies install chesi, app ni run chesi test chestundi. |
| **3. Nagios Core** | Continuous Monitoring & Alerting | "Security camera & Watchman" — 24/7 CPU, RAM, Backend, Frontend health check chestundi. |

---

## 3. Terraform In Detail (Infrastructure as Code)

### A. Terraform Ante Enti? Enduku Vaadutunnam?
- **English**: Terraform is an open-source Infrastructure as Code (IaC) tool created by HashiCorp that lets you define cloud and on-premise resources in human-readable configuration files (HCL - HashiCorp Configuration Language).
- **TelEnglish**: Normal ga docker commands (`docker network create`, `docker run...`) manual ga terminal lo kodithe typing errors ravachu, malli repu replicate cheyadam kashtam. Terraform lo anni resources ni oka code file lo rasi pedatham (`main.tf`). `terraform apply` kodithe, adi exact ga aa network, volume, containers ni automatically create chestundi.

### B. Terraform State File (`terraform.tfstate`) Mukhyata Enti?
- **Concept**: Terraform manam raste resources ki and actual ga system lo create aina resources ki madhya state ni track cheyadaniki `terraform.tfstate` ane JSON file ni maintain chestundi.
- **Why it matters**: Rendo sari manam `terraform apply` chesinappudu, state file chusi "Idhi already undi, malli create cheyakarledu" ani gurthupattidi.
- **Data Safety (Persistent Volume)**: Mana project lo ChromaDB vectors and SQLite chat history untayi. Terraform lo `docker_volume.state_volume` define chesam. Container restart aina leda destroy aina, mana documents data delete avvadu, volume lo safe ga untundi!

### C. Terraform Files Explanation (Line by Line)

#### 1. `devops/terraform/versions.tf`
```hcl
terraform {
  required_version = ">= 1.5.0"
  required_providers {
    docker = {
      source  = "kreuzwerker/docker"
      version = "~> 3.0.2"
    }
  }
}
```
- **Line 2**: Terraform version minimum 1.5.0 undali ani check chestundi.
- **Line 4-7**: Docker tho matladadaniki official community provider `kreuzwerker/docker` plugin ni Terraform Registry nunchi download chesukuntundi.

#### 2. `devops/terraform/provider.tf`
```hcl
provider "docker" {
  host = var.docker_host
}
```
- Docker daemon tho connect avvadaniki Unix socket (`unix:///var/run/docker.sock`) ni use chestundi.

#### 3. `devops/terraform/main.tf`
```hcl
# 1. Docker Network
resource "docker_network" "app_network" {
  name   = var.network_name
  driver = "bridge"
}
```
- Frontend and backend containers madhya secure communication kosam `rag-assistant-network` ane dedicated bridge network ni create chestundi.

```hcl
# 2. Persistent Volume
resource "docker_volume" "state_volume" {
  name = var.volume_name
}
```
- ChromaDB vector embeddings and SQLite chat memory ni save cheyadaniki `rag-assistant-state` ane persistent volume create chestundi.

```hcl
# 3. Backend Container
resource "docker_container" "backend" {
  name  = "rag-agent-backend"
  image = docker_image.backend.image_id
  volumes {
    volume_name    = docker_volume.state_volume.name
    container_path = "/app/state"
  }
  ports {
    internal = 8000
    external = var.backend_port
  }
  env = [
    "GOOGLE_API_KEY=${var.google_api_key}",
    "CHROMA_DIR=/app/state/chroma_db",
    "SQLITE_PATH=/app/state/memory.sqlite"
  ]
}
```
- FastAPI server ni port 8000 lo run chestundi, persistent volume ni `/app/state` ki attach chestundi, and environment variables inject chestundi.

### D. Terraform Commands & Expected Output

```bash
cd devops/terraform

# 1. Provider download cheyadaniki:
terraform init
# Expected: "Terraform has been successfully initialized!"

# 2. Syntax check cheyadaniki:
terraform validate
# Expected: "Success! The configuration is valid."

# 3. Plan chudadaniki:
terraform plan
# Expected: Plan: 4 to add, 0 to change, 0 to destroy.

# 4. Provision cheyadaniki:
terraform apply -auto-approve
# Expected: "Apply complete! Resources: 4 added, 0 changed, 0 destroyed."
```

---

## 4. Ansible In Detail (Configuration Management & Deployment)

### A. Ansible Ante Enti? Terraform Unte Ansible Enduku?
- **English**: Ansible is an agentless automation engine that automates configuration management, cloud provisioning, application deployment, and intra-service orchestration using human-readable YAML playbooks.
- **TelEnglish**: 
  - **Terraform** anedi "Infrastructure" (Networks, Volumes, Containers) create cheyadaniki best.
  - **Ansible** anedi "Configuration & Orchestration" ki best — ante system lo packages unnaayo ledo check cheyadam, `.env` file ni configure cheyadam, containers build chesi run cheyadam, and application health endpoint (`/api/health`) 200 OK vachindo ledo retry chesi verify cheyadam.
  - Rendu kalisi pani chesthe complete automation avuthundi!

### B. Idempotency Ante Enti?
- **Definition**: Idempotency ante oka command/playbook ni manam ennisarlu execute chesina sare, system state maaradu. Marpu avasaram unte ne marusthundi, already unte `ok` ani skip chestundi. Mana playbooks lo eppudaina run chesina system break avvadu.

### C. Ansible Roles Explanation

1. **`roles/prerequisites`**: System lo `curl`, `git`, package managers unnaayo ledo check chestundi.
2. **`roles/docker_setup`**: Docker engine live ga unda leda (`docker info`), compose plugin unda leda assert chestundi.
3. **`roles/app_deploy`**: Root directory lo `.env` file unte verify chestundi, lekapothe `.env.example` nunchi create chestundi. Tarvata `docker compose up -d --build` run chestundi.
4. **`roles/health_check`**: Backend health URL `http://127.0.0.1:8000/api/health` ki HTTP GET call pampi, `status: ok` and documents count vache varaku retry (with delay) chesi verify chestundi!

### D. Ansible Commands & Expected Output

```bash
cd devops/ansible

# Playbook syntax verify cheyadaniki:
ansible-playbook -i inventory playbooks/site.yml --syntax-check
# Expected: playbooks/site.yml: OK

# Deployment run cheyadaniki:
ansible-playbook -i inventory playbooks/site.yml
```

Expected Output:
```text
PLAY RECAP *********************************************************************
localhost                  : ok=9    changed=1    unreachable=0    failed=0
```

---

## 5. Nagios Core Monitoring In Detail

### A. Nagios Core Ante Enti? Enduku Vaadutunnam?
- **English**: Nagios Core is an enterprise open-source monitoring and alerting engine that continuously monitors servers, switches, applications, and services, alerting users when things go wrong and notifying when they recover.
- **TelEnglish**: Application deploy chesaka manam continuous ga kurchuni check cheyalem. Backend container crash aina, memory 90% nindina, FastAPI 500 error ichina manaki ventane teliyali. Nagios Core oka watchman laga eppudu continuous ga check chesthu, web UI lo green (OK), yellow (WARNING), red (CRITICAL) chupisthundi.

### B. Host Checks vs. Service Checks Difference (Interview Favorite Question!)
- **Host Check**: Physical machine leda container online lo unda leda ani chusedi. Example: `Host-Machine` ki ICMP Ping call pampi, packet drop lekunda alive ga unda leda ani check chestundi. Results: `UP` or `DOWN`.
- **Service Check**: Host lo run ayye specific software / endpoint ela pani chestundi ani chusedi. Example: `FastAPI RAG Health Endpoint` check lo HTTP GET request pampi, status `ok` undo ledo, response time 2 seconds kante thakkuva undo ledo check chestundi. Results: `OK`, `WARNING`, `CRITICAL`.

### C. Custom Monitoring Plugins
1. **`check_rag_health.sh`**:
   - `/api/health` endpoint ki curl call chestundi.
   - Response code 200 unte OK. Latency > 2s aithe WARNING, > 5s aithe CRITICAL.
   - JSON response lo `status: "ok"` unda leda and enni documents indexed ayyayo parse chestundi.
2. **`check_frontend_status.sh`**:
   - React frontend (`:8080`) online lo unda leda check chestundi.
3. **`check_docker_container.sh`**:
   - `docker inspect` vadukuni container state `running` unte 0 (OK), `exited` unte 2 (CRITICAL) return chestundi.
4. **`check_memory.sh`**:
   - Linux `/proc/meminfo` nunchi RAM percentage calculate chesi, 80% daatithe WARNING, 90% daatithe CRITICAL alert istundi.

### D. Nagios Run Cheyadam Ela?

```bash
cd devops/nagios
docker compose -f docker-compose.nagios.yml up -d
```
- **Web UI Open Cheyandi**: [http://localhost:8085](http://localhost:8085)
- **Username**: `nagiosadmin`
- **Password**: `nagiosadmin`
- Left side menu lo **"Services"** click cheste anni services (CPU, Memory, Backend, Frontend) green color **OK** lo kanipisthayi!

---

## 6. Real-Time Failure & Alert Testing (Demonstration)

DevOps project lo main markulu padedhi: **"Oka service fail aithe monitoring catch chesinda leda?"** ani chupinchinappudu.

Mana daggara ready-made testing script undi:
```bash
./devops/scripts/test_monitoring_alert.sh
```

**What Happens in this Test:**
1. First, backend healthy ga undi ani verify chestundi (`OK`).
2. Tarvata `docker stop rag-agent-backend` ani backend container ni aapesthundi!
3. Ventane `check_rag_health.sh` run chesthe:
   `CRITICAL - Backend unreachable at http://127.0.0.1:8000/api/health (Connection failed)` ani exit code 2 istundi!
4. Nagios Web UI lo Backend service **CRITICAL (RED)** ga maripotundi!
5. Tarvata `docker start rag-agent-backend` container ni malli start chestundi.
6. Konni seconds lo Nagios check run ayyi, malli **OK (GREEN)** loki automatic ga recover avuthundi!

---

## 7. Common Errors & Troubleshooting (Pani Cheyakapothe Em Cheyali?)

| Error | Reason | Solution |
|---|---|---|
| `Cannot connect to the Docker daemon` | WSL2 lo Docker service aagipoyindi | Run: `sudo service docker start` |
| `Port 8000 already allocated` | Patha Python/Uvicorn process run avuthundi | Port ni free cheyandi leda `variables.tf` lo port marchandi |
| `terraform: command not found` | Terraform install avvaledu | `sudo apt-get install -y terraform` |
| `Nagios 401 Unauthorized` | Password thappu type chesaru | Default: `nagiosadmin` / `nagiosadmin` |
