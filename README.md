<div align="center">

# EvidenceGraph & DevOps Automation

### Autonomous multi-source research with traceable claims, evidence links, contradiction detection, explainable confidence, and complete local DevOps automation (Terraform, Ansible, Nagios Core).

[![Python](https://img.shields.io/badge/Python-3.12-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-async-009688?style=for-the-badge&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![LangChain](https://img.shields.io/badge/LangChain-1.3-1C3C3C?style=for-the-badge&logo=langchain&logoColor=white)](https://python.langchain.com/)
[![LangGraph](https://img.shields.io/badge/LangGraph-1.2-1C3C3C?style=for-the-badge)](https://langchain-ai.github.io/langgraph/)
[![LangSmith](https://img.shields.io/badge/LangSmith-traced%20%26%20evaluated-FF6F61?style=for-the-badge)](https://smith.langchain.com/)
<br/>
[![React](https://img.shields.io/badge/React-19-61DAFB?style=for-the-badge&logo=react&logoColor=black)](https://react.dev/)
[![TypeScript](https://img.shields.io/badge/TypeScript-6-3178C6?style=for-the-badge&logo=typescript&logoColor=white)](https://www.typescriptlang.org/)
[![Tailwind CSS](https://img.shields.io/badge/Tailwind-v4-06B6D4?style=for-the-badge&logo=tailwindcss&logoColor=white)](https://tailwindcss.com/)
[![Docker](https://img.shields.io/badge/Docker-compose-2496ED?style=for-the-badge&logo=docker&logoColor=white)](https://www.docker.com/)
[![Terraform](https://img.shields.io/badge/Terraform-IaC-7B42BC?style=for-the-badge&logo=terraform&logoColor=white)](https://www.terraform.io/)
[![Ansible](https://img.shields.io/badge/Ansible-Automation-EE0000?style=for-the-badge&logo=ansible&logoColor=white)](https://www.ansible.com/)
[![Nagios](https://img.shields.io/badge/Nagios-Monitoring-339933?style=for-the-badge&logo=nagios&logoColor=white)](https://www.nagios.org/)

<img src="docs/hero-dark.png" alt="Agentic RAG Assistant — streaming answer with live agent timeline and cited sources" width="100%" />

</div>

---

A production-grade **EvidenceGraph** research system built on **LangChain + LangGraph + LangSmith**, fully integrated with **Local DevOps Automation (Terraform, Ansible, Nagios Core)**. The agent retrieves private documents and public web evidence, then the research stream derives only citation-backed claims, links claims to evidence, detects numerical conflicts, and calculates confidence from measurable signals. 

Answer tokens, safe high-level progress, claims, evidence links, contradictions, and confidence updates stream to a React 19 workspace over Server-Sent Events.

---

## ✨ Highlights

- 🧭 **Research modes** — Quick Answer preserves the fast chat flow; Research and Deep Research add evidence analysis without duplicating the agent implementation.
- 🤖 **Agentic loop, not a fixed chain** — a LangGraph `create_agent` ReAct agent decides when to retrieve documents, when to search the web, and when it has enough to answer.
- 📚 **Dual retrieval** — RAG over a persisted Chroma vector store **+** live web search (Tavily, with keyless DuckDuckGo fallback).
- 👤 **Resume & Personal Profile Intelligence** — Automatically understands candidate and author identity queries (*"what's my name?"*, *"my skills"*, *"my experience"*), prioritizing header and profile chunks without hallucinating.
- 🔎 **EvidenceGraph analysis** — typed claims and evidence, source reliability/freshness heuristics, numerical contradiction detection, citation coverage, and explainable confidence breakdowns.
- ⚡ **Streams research progress** — a custom multi-channel `astream` → SSE bridge surfaces token deltas, tool start/stop, sources, claims, evidence links, contradictions, and confidence updates in real time.
- 🪄 **Research workspace** — React 19 + Vite + Tailwind v4 with mode selection, bottom chat composer document upload, right-sidebar **Uploaded Documents** inspector with 1-click delete, clickable citations, markdown answers, and dark mode.
- 🏗️ **Terraform Infrastructure as Code (IaC)** — Provisions Docker bridge network, persistent state volume for ChromaDB & SQLite, backend & frontend containers.
- 📜 **Ansible Configuration & Deployment** — Idempotent configuration management, dependency checks, `.env` deployment, container startup, and `/api/health` validation.
- 🛡️ **Nagios Core Continuous Monitoring** — 24x7 monitoring for host CPU/RAM/Disk, Docker container lifecycle, FastAPI backend health, and React frontend availability with web dashboard.
- 🔬 **Real evaluation suite** — a LangSmith dataset scored by LLM-as-judge correctness, RAG groundedness & retrieval-relevance, and a citation heuristic, plus a pairwise model comparison.

---

## 🏗️ Architecture

```mermaid
flowchart TD
    subgraph DevOps_Automation ["DevOps Automation & Monitoring (devops/)"]
        TF["Terraform (IaC)"] -->|Creates Network, Volume & Containers| DOCKER[("Docker Engine")]
        ANS["Ansible (Playbooks)"] -->|Configures, Deploys & Health Checks| DOCKER
        NAG["Nagios Core 4.x (:8085)"] -->|Continuous 24x7 Monitoring| HOST["Host System + Containers + APIs"]
    end

    subgraph Application_Stack ["EvidenceGraph Application Stack"]
        U([User]) --> FE["React 19 UI<br/>Vite · Tailwind v4 (:5173 / :8080)"]
        FE -- "POST /api/chat/stream" --> API[FastAPI Backend :8000]
        API == "SSE: tokens · steps · evidence graph" ==> FE
        API --> AG["LangGraph ReAct Agent<br/>(create_agent)"]
        AG -->|retrieve_documents| VS[("Chroma Vector Store<br/>Persistent")]
        AG -->|web_search| WEB[("Tavily / DuckDuckGo")]
        AG --- MEM[("AsyncSqliteSaver<br/>Thread Memory")]
        EMB["Gemini Embeddings<br/>gemini-embedding-001"] --- VS
        AG --> EG["EvidenceGraph Analysis<br/>claims · conflicts · confidence"]
        EG --> FE
        AG -. auto-traced .-> LS[("LangSmith<br/>traces · datasets · evals")]
    end

    DevOps_Automation -. Manages & Monitors .-> Application_Stack
```

---

## 🚀 Quickstart

### 1. Prerequisites & Environment Setup

```bash
git clone https://github.com/manjunadh248/agentic_rag_assistant.git
cd agentic_rag_assistant
cp .env.example .env      # Fill in GOOGLE_API_KEY
```

### 2. Local Development (Separate Terminals)

```bash
# Terminal 1: Backend
uv sync
uv run uvicorn rag_agent.api:app --reload --host 127.0.0.1 --port 8000

# Terminal 2: Frontend
cd frontend && npm install && npm run dev    # Available at http://localhost:5173
```

---

## 🛠️ DevOps Automation (Terraform · Ansible · Nagios)

The `devops/` directory provides complete local DevOps automation for Ubuntu 24.04 on WSL2 or native Linux.

### One-Click Execution

```bash
cd devops/scripts
chmod +x run_all_devops.sh test_monitoring_alert.sh
./run_all_devops.sh
```

### Step-by-Step Manual DevOps Workflow

#### Step 1: Terraform Infrastructure Provisioning
```bash
cd devops/terraform
terraform init
terraform plan
terraform apply -auto-approve
```
- **Network**: Creates `rag-assistant-network`.
- **Persistent Volume**: Creates `rag-assistant-state` (ensuring ChromaDB vectors and SQLite memory persist across container re-creations).
- **Containers**: Provisions `rag-agent-backend` (:8000) and `rag-agent-frontend` (:8080).

#### Step 2: Ansible Configuration & Deployment
```bash
cd ../ansible
ansible-playbook -i inventory playbooks/site.yml
```
- Validates system packages (`curl`, `git`).
- Validates Docker service and Compose plugin.
- Injects `.env` configuration and deploys containers idempotently.
- Polls `http://127.0.0.1:8000/api/health` until status is `ok` and indexed documents are verified.

#### Step 3: Nagios Core 24x7 Monitoring
```bash
cd ../nagios
docker compose -f docker-compose.nagios.yml up -d
```
- Open Nagios Dashboard: **[http://localhost:8085](http://localhost:8085)**
- Credentials: User: `nagiosadmin` | Pass: `nagiosadmin`
- Monitors:
  - Host CPU load (`check_local_load`)
  - Host RAM usage (`check_memory.sh` - Warn: 80%, Crit: 90%)
  - Host root disk space (`check_local_disk`)
  - Docker container state (`check_docker_container.sh`)
  - FastAPI health & latency (`check_rag_health.sh`)
  - React frontend HTTP availability (`check_frontend_status.sh`)

#### Step 4: Monitoring Fault-Injection & Recovery Test
```bash
./devops/scripts/test_monitoring_alert.sh
```
*Stops the backend container, verifies Nagios custom plugins detect `CRITICAL (Exit Code 2)` and turn the dashboard red, then restarts the container and verifies automatic recovery back to green `OK`.*

---

## 🔌 API Endpoints

| Method | Path | Description |
|---|---|---|
| `GET`  | `/api/health` | Service status, active models, web backend, indexed document chunk count |
| `GET`  | `/api/documents` | List of all unique indexed document filenames and their chunk counts |
| `DELETE` | `/api/documents/{name}` | Deletes all chunks belonging to a specific document |
| `POST` | `/api/ingest` | Multipart upload for PDF, Markdown, and TXT files |
| `POST` | `/api/chat/stream` | Server-Sent Events (SSE) research stream (`quick`, `research`, `deep`) |
| `POST` | `/api/feedback` | Forwards user thumbs up/down rating into LangSmith |

---

## 📁 Repository Structure

```text
├── devops/                           # Complete Local DevOps Automation
│   ├── docker-compose.yml            # Integrated App + Monitoring Compose
│   ├── terraform/                    # Infrastructure as Code (kreuzwerker/docker)
│   │   ├── versions.tf, provider.tf, variables.tf, main.tf, outputs.tf
│   ├── ansible/                      # Configuration Management & Deployment
│   │   ├── ansible.cfg, inventory, group_vars/all.yml, playbooks/, roles/
│   ├── nagios/                       # Continuous Monitoring & Alerting
│   │   ├── docker-compose.nagios.yml # Instant Nagios Core container (:8085)
│   │   ├── configs/                  # nagios.cfg, hosts.cfg, services.cfg, commands.cfg
│   │   ├── plugins/                  # Custom bash monitoring checks
│   │   └── scripts/                  # Automated native Ubuntu 24.04 installer
│   ├── scripts/                      # run_all_devops.sh, test_monitoring_alert.sh
│   ├── README.md                     # Detailed DevOps English Guide
│   └── DEVOPS_EXPLANATION_TELENGLISH.md # Complete TelEnglish DevOps Guide
├── frontend/                         # React 19 + TypeScript + Tailwind v4 + Vite
│   ├── src/components/documents/     # UploadedDocsPanel with 1-click delete
│   ├── src/components/chat/          # MessageList and bottom Composer with upload
│   └── src/hooks/useAgentStream.ts   # SSE streaming hook
├── src/rag_agent/                    # FastAPI + LangGraph Agent
│   ├── agent.py                      # ReAct agent with personal profile intelligence
│   ├── tools.py                      # Enhanced retrieve_documents & web_search
│   ├── api.py                        # REST & SSE endpoints
│   ├── evidence.py                   # Claims, contradictions & confidence scoring
│   ├── ingest.py                     # Document loaders & chunking
│   └── vectorstore.py                # ChromaDB persistent store
├── tests/                            # Pytest test suite
├── docker-compose.yml                # Root application compose
├── Dockerfile.backend                # Backend container definition
└── PROJECT_EXPLANATION_TELENGLISH.md # Full project guide in TelEnglish
```

---

## 📄 License & Credits

Built with ❤️ by **[Manjunadha](https://github.com/manjunadh248)**. Open-source under the MIT License.
