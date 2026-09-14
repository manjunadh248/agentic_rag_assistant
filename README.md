<div align="center">

# EvidenceGraph

### Autonomous multi-source research with traceable claims, evidence links, contradiction detection, and explainable confidence.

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
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow?style=for-the-badge)](./LICENSE)

<img src="docs/hero-dark.png" alt="Agentic RAG Assistant — streaming answer with live agent timeline and cited sources" width="100%" />

</div>

---

A production-shaped **EvidenceGraph** research system built on **LangChain + LangGraph + LangSmith**. The existing agent retrieves private documents and public web evidence, then the research stream derives only citation-backed claims, links claims to evidence, detects numerical conflicts, and calculates confidence from measurable signals. Answer tokens, safe high-level progress, claims, evidence links, contradictions, and confidence updates stream to a React 19 workspace over Server-Sent Events.

## ✨ Highlights

- 🧭 **Research modes** — Quick Answer preserves the fast chat flow; Research and Deep Research add evidence analysis without duplicating the agent implementation.
- 🤖 **Agentic loop, not a fixed chain** — a LangGraph `create_agent` ReAct agent decides when to retrieve documents, when to search the web, and when it has enough to answer.
- 📚 **Dual retrieval** — RAG over a persisted Chroma vector store **+** live web search (Tavily, with a keyless DuckDuckGo fallback).
- 🔎 **EvidenceGraph analysis** — typed claims and evidence, source reliability/freshness heuristics, numerical contradiction detection, citation coverage, and explainable confidence breakdowns.
- ⚡ **Streams research progress** — a custom multi-channel `astream` → SSE bridge surfaces token deltas, tool start/stop, sources, claims, evidence links, contradictions, and confidence updates in real time.
- 🪄 **Research workspace** — React 19 + Vite + Tailwind v4 with mode selection, evidence metrics, claim/evidence inspection, clickable citations, document ingestion, markdown answers, and dark mode.
- 🔬 **Real evaluation suite** — a LangSmith dataset scored by LLM-as-judge correctness, RAG groundedness & retrieval-relevance, and a citation heuristic, plus a pairwise model comparison.
- 🐳 **One command to run** — `docker compose up` brings up the backend and a single-origin nginx-served frontend.

## 🖼️ Screenshots

| Light | Dark |
|---|---|
| <img src="docs/chat-light.png" width="100%"/> | <img src="docs/hero-dark.png" width="100%"/> |

The right-hand inspector shows the **agent activity timeline** (each tool call with running → done state) and the **sources** panel; inline `[1]`,`[2]` chips in the answer jump to the matching source card.

## 🏗️ Architecture

```mermaid
flowchart LR
    U([User]) --> FE["React 19 UI<br/>Vite · Tailwind v4"]
    FE -- "POST /api/chat/stream" --> API[FastAPI]
    API == "SSE: tokens · steps · evidence graph" ==> FE
    API --> AG["LangGraph agent<br/>(create_agent)"]
    AG -->|retrieve_documents| VS[("Chroma<br/>vector store")]
    AG -->|web_search| WEB[("Tavily / DuckDuckGo")]
    AG --- MEM[("AsyncSqliteSaver<br/>thread memory")]
    EMB["Gemini<br/>gemini-embedding-001"] --- VS
    AG --> EG["EvidenceGraph analysis<br/>claims · conflicts · confidence"]
    EG --> FE
    AG -. auto-traced .-> LS[("LangSmith<br/>traces · datasets · evals")]
```

### Agent control flow (the ReAct loop)

```mermaid
flowchart TD
    S([user message]) --> M["model node<br/>Gemini Flash"]
    M --> D{tool calls?}
    D -->|yes| T["tools node<br/>retrieve_documents · web_search"]
    T --> M
    D -->|no| E([answer with inline citations])
```

`create_agent` compiles exactly this graph. It loops the model ↔ tools edge until the model emits a final answer with no further tool calls — that is the "agentic" behaviour, as opposed to a one-shot retrieve-then-generate chain.

### EvidenceGraph flow

```mermaid
flowchart LR
  Q([Question]) --> R["Retrieve evidence"]
  R --> C["Extract cited claims"]
  C --> L["Link claims to evidence"]
  L --> X["Detect contradictions"]
  X --> S["Score reliability, freshness, and confidence"]
  S --> A([Explainable answer])
```

The deterministic analysis layer only creates claims from sentences containing citations that match retrieved sources. It does not invent unsupported claims or evidence.

### Streaming contract

The backend runs `agent.astream(stream_mode=["messages", "updates", "custom"])` and maps each channel to a flat SSE event the frontend can consume without knowing any LangGraph internals.

```mermaid
sequenceDiagram
    participant FE as React (useAgentStream)
    participant API as FastAPI
    participant AG as LangGraph astream
    FE->>API: POST /api/chat/stream {message, thread_id}
    API-->>FE: event: start
    AG->>API: updates (tool call decided)
    API-->>FE: event: tool_start
    AG->>API: custom (retrieved chunks)
    API-->>FE: event: sources
    AG->>API: updates (tool result)
    API-->>FE: event: tool_end
    AG->>API: messages (token deltas)
    API-->>FE: event: token ×N
    API-->>FE: event: end
```

| Event | Channel | Payload |
|---|---|---|
| `start` | — | `{ thread_id }` |
| `token` | `messages` | `{ delta, node }` — incremental answer text |
| `tool_start` | `updates` | `{ id, tool, args }` |
| `tool_end` | `updates` | `{ id, tool, ok, result_preview }` |
| `sources` | `custom` | `{ tool, sources: [{ id, citation, kind, title, url?, snippet, score? }] }` |
| `planning` | — | `{ mode }` |
| `claim_detected` | analysis | `{ claim }` |
| `evidence_linked` | analysis | `{ claim_id, evidence_id }` |
| `contradiction_detected` | analysis | `{ contradiction }` |
| `confidence_updated` | analysis | `{ confidence }` |
| `research_complete` | analysis | `{ mode, graph }` |
| `error` | — | `{ message, fatal }` |
| `end` | — | `{ thread_id }` |

## 🧰 Tech stack

| Layer | Stack |
|---|---|
| **Agent / orchestration** | LangGraph 1.2 (`create_agent`, `AsyncSqliteSaver`), LangChain 1.3 |
| **LLMs** | Google Gemini — `gemini-2.5-flash-lite` (routine) · `gemini-2.5-flash` (synthesis); `gemini-embedding-001` |
| **Retrieval** | Chroma 1.5 (persisted) · `RecursiveCharacterTextSplitter` · Tavily / DuckDuckGo |
| **Observability** | LangSmith 0.8 tracing · `openevals` LLM-as-judge |
| **Backend** | FastAPI · `sse-starlette` · pydantic-settings · uv · Python 3.12 |
| **Frontend** | React 19 · Vite 8 · TypeScript 6 · Tailwind v4 · Shiki · lucide-react |
| **Delivery** | Docker Compose (backend + nginx single-origin proxy) |

## 🚀 Quickstart

```bash
git clone https://github.com/dkleptsov/agentic-rag-assistant.git
cd agentic-rag-assistant
cp .env.example .env      # fill in GOOGLE_API_KEY (TAVILY_API_KEY + LANGSMITH_* recommended)
```

### Docker (recommended)

```bash
docker compose up -d --build
# UI:   http://localhost:8080
# API:  http://localhost:8000/api/health
docker compose logs -f backend
docker compose down
```

The frontend container serves the built UI and proxies `/api` to the backend, so everything is single-origin — no CORS.

### Local dev

```bash
# backend
uv sync
uv run uvicorn rag_agent.api:app --reload          # :8000

# frontend (separate terminal)
cd frontend && npm ci && npm run dev               # :5173, proxies /api → :8000
```

On Windows, if `uv run uvicorn` reports `uv trampoline failed to canonicalize script path`, start the backend directly with the project interpreter:

```powershell
.\.venv\Scripts\python.exe -m uvicorn rag_agent.api:app --reload --host 127.0.0.1 --port 8000
```

The frontend is available at `http://127.0.0.1:5173` unless that port is busy; Vite will select the next available port. Select **Quick**, **Research**, or **Deep Research** from the EvidenceGraph sidebar before asking a question.

On first boot the backend ingests `data/sample_docs/` (a fictional "Aurora" analytics platform) into a persisted Chroma store. Add your own PDF/TXT/Markdown via the **Upload docs** button.

## ⚙️ Configuration

<details>
<summary>Environment variables</summary>

| Variable | Required | Default | Purpose |
|---|---|---|---|
| `GOOGLE_API_KEY` | ✅ | — | LLMs + embeddings |
| `TAVILY_API_KEY` | ➖ | — | Web search (falls back to keyless DuckDuckGo if unset) |
| `LANGSMITH_TRACING` | ➖ | `false` | Master switch for tracing |
| `LANGSMITH_API_KEY` | ➖ | — | LangSmith auth (tracing + evals) |
| `LANGSMITH_PROJECT` | ➖ | `resume-demo-rag-agent` | Trace project name |
| `MODEL_FAST` | ➖ | `gemini-2.5-flash-lite` | Routine-step and evaluation model |
| `MODEL_HEAVY` | ➖ | `gemini-2.5-flash` | Planning / synthesis model |
| `EMBEDDING_MODEL` | ➖ | `gemini-embedding-001` | Embeddings |
| `RETRIEVER_K` | ➖ | `4` | Chunks retrieved per query |

</details>

## 🔌 API

| Method | Path | Description |
|---|---|---|
| `GET`  | `/api/health` | models, web backend, tracing flag, indexed-chunk count |
| `POST` | `/api/ingest` | multipart upload → `{ chunks_added, files }` |
| `POST` | `/api/chat/stream` | SSE stream (see the streaming contract above) |
| `POST` | `/api/feedback` | forward a thumbs up/down score to LangSmith |

`POST /api/chat/stream` accepts `{ "message": "...", "thread_id": "...", "mode": "quick|research|deep" }`. The `mode` field defaults to `quick`, so existing clients remain compatible.

```bash
curl -N -X POST http://localhost:8000/api/chat/stream \
  -H 'Content-Type: application/json' \
  -d '{"message":"What auth does Aurora use, and what is mTLS? Cite sources."}'
```

## 🔬 Observability & Evaluation (LangSmith)

Tracing turns on automatically when `LANGSMITH_TRACING=true` and `LANGSMITH_API_KEY` are set — every LLM call, tool call, and graph node is captured as one nested trace with token counts and latency. **Zero code changes** (the `@traceable` decorator is reserved for non-LangChain helpers).

```bash
uv run python -m evals.create_dataset   # seed the "resume-demo-rag-qa" dataset
uv run python -m evals.run_evals        # run the experiment; prints the results URL
uv run python -m evals.run_pairwise     # Gemini Flash vs Flash Lite, side-by-side
```

**Baseline results** (`run_evals`, 12 examples):

| Evaluator | Score | What it measures |
|---|:---:|---|
| `correctness` | **1.00** | LLM-as-judge vs. reference answer (openevals) |
| `retrieval_relevance` | **0.92** | retrieved context relevant to the question (RAG) |
| `groundedness` | **0.75** | answer supported by retrieved context (RAG faithfulness)\* |
| `cites_sources` | **1.00** | answer actually cites its sources (heuristic) |

\* Below 1.0 by design — the dataset includes general-knowledge questions answered via web search, which have no document context to be "grounded" against.

`run_pairwise` runs the dataset against two models and an LLM preference judge, producing LangSmith's side-by-side **comparison view** (`rag-agent-heavy` vs `rag-agent-fast`).

## 🎯 What this project demonstrates

| Capability | Where it shows up |
|---|---|
| **LangGraph agents** | `create_agent` ReAct loop, `AsyncSqliteSaver` per-`thread_id` memory, multi-mode `astream` |
| **Custom streaming** | mapping `messages`/`updates`/`custom` channels → a clean SSE contract for the UI |
| **EvidenceGraph analysis** | citation-backed claims, evidence links, contradiction detection, reliability/freshness heuristics, and confidence breakdown |
| **RAG engineering** | loaders → chunking → embeddings → Chroma → retriever tool with source attribution |
| **LLM evaluation** | LangSmith datasets, LLM-as-judge + RAG metrics, custom evaluators, pairwise experiments |
| **Async backend** | FastAPI lifespan-managed agent, streaming `EventSourceResponse`, file ingestion |
| **Modern frontend** | React 19 + TS streaming hook (`fetch` + `ReadableStream`), Tailwind v4, accessible dark mode |
| **Delivery** | reproducible uv + Docker Compose, single-origin nginx proxy, secrets via env |

## 📂 Project structure

```
src/rag_agent/        FastAPI app + LangGraph agent
  ├─ agent.py         create_agent + system prompt
  ├─ tools.py         retrieve_documents (RAG) + web_search (Tavily/DDG)
  ├─ streaming.py     astream → SSE event mapping
  ├─ evidence.py      typed claims, evidence, contradictions, and confidence analysis
  ├─ api.py           /health /ingest /chat/stream /feedback
  ├─ ingest.py        loaders → splitter → Chroma
  └─ config.py,llms.py,embeddings.py,vectorstore.py,schemas.py
frontend/             React 19 + Vite + Tailwind v4
  └─ src/hooks/useAgentStream.ts   ← the streaming state machine
  └─ src/lib/sse.ts                ← POST-SSE parser
evals/                LangSmith dataset + evaluation scripts
data/sample_docs/     demo corpus (auto-ingested on first boot)
docker-compose.yml    backend (uvicorn) + frontend (nginx)
```

## 🧩 Engineering notes & design decisions

- **`create_agent` plus a typed analysis layer** — the existing tool-calling ReAct loop remains fully traceable and streamable, while EvidenceGraph analysis derives an inspectable graph from the actual cited results.
- **Tool events come from the `updates` channel, not `messages`** — streamed tool-call *argument* deltas are unreliable, so `tool_start`/`tool_end` are derived from completed node updates while answer text streams from `messages`.
- **SSE, not WebSockets** — the data flow is one-directional server→client; SSE is simpler, auto-reconnects, and needs no extra protocol. The frontend uses `fetch` + `ReadableStream` (not `EventSource`) so it can POST a JSON body.
- **Provider-configurable models** — the Gemini model and embedding identifiers live in `.env`, so you can switch to models enabled for your own Google AI Studio account without code changes.
- **Graceful degradation** — web search prefers Tavily but falls back to keyless DuckDuckGo; rate-limit errors surface as a non-fatal event instead of breaking the stream.

## 🗺️ Roadmap

- Persistent research-session history and graph retrieval endpoints
- Interactive pan/zoom graph visualization and mobile inspector drawer
- Temporal conflict resolution using explicit publication/effective dates
- Contradictory-document evaluation datasets and confidence calibration metrics
- Hybrid (dense + BM25) retrieval and a cross-encoder reranking step
- Token-level streaming citations (highlight sources as they're used)
- Online evaluation + the in-UI feedback loop wired to `/api/feedback`
- Auth and per-user document collections

## 👤 Author

**manjunadh** — AI/ML Engineer (agentic LLM systems · applied ML · full-stack)

[![Website](https://img.shields.io/badge/Website-kleptsov.com-58A6FF?style=for-the-badge&logo=safari&logoColor=white)](https://kleptsov.com)
[![LinkedIn](https://img.shields.io/badge/LinkedIn-0A66C2?style=for-the-badge&logo=linkedin&logoColor=white)](https://www.linkedin.com/in/kleptsov/)
[![GitHub](https://img.shields.io/badge/GitHub-dkleptsov-181717?style=for-the-badge&logo=github&logoColor=white)](https://github.com/dkleptsov)

## 📄 License

[MIT](./LICENSE) © 2026 manjunadh
