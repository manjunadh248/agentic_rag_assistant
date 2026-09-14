# Agentic RAG Assistant — Project Documentation

## Project Overview
The **Agentic RAG Assistant** is a portfolio-grade, production-shaped demonstration of an agentic Retrieval-Augmented Generation (RAG) system. It showcases advanced AI engineering skills including LangGraph agent orchestration, custom streaming, dual retrieval, and real-time LLM evaluation.

## Architecture

### Backend (Python / FastAPI)
- **FastAPI** serves REST endpoints and a streaming `/api/chat/stream` endpoint via Server-Sent Events (SSE)
- **LangGraph `create_agent`** compiles a ReAct (Reason + Act) loop that decides which tools to call
- **Tools**:
  - `retrieve_documents` — semantic similarity search over Chroma vector store
  - `web_search` — live web search via Tavily API (with keyless DuckDuckGo fallback)
- **`AsyncSqliteSaver`** — per-thread conversation memory stored in SQLite
- **`agent_event_stream`** — maps three LangGraph stream channels (messages, updates, custom) to a clean SSE protocol

### Frontend (React 19 + TypeScript)
- **`useAgentStream`** hook — a `useReducer`-based state machine consuming SSE events
- **Real-time rendering**: token streaming, tool activity timeline, citation chips `[1]`, `[2]`
- **UploadDialog** — drag-and-drop PDF/TXT/Markdown ingestion that triggers reindexing
- **Dark mode** — class-based, Tailwind v4 tokens
- **Syntax highlighting** — Shiki dual-theme (light + dark)

## Streaming Contract
The backend uses `agent.astream(stream_mode=["messages", "updates", "custom"])` and maps each channel to SSE events:
- `start` — stream initiated with thread_id
- `token` — incremental assistant text delta
- `tool_start` — agent decided to call a tool (with tool name and args)
- `tool_end` — tool returned a result
- `sources` — retrieved document or web snippets with citation metadata
- `end` — stream complete
- `error` — non-fatal or fatal error

## Evaluation Suite (LangSmith)
- **Dataset**: 12 curated Q&A pairs about the demo corpus
- **Evaluators**: correctness (LLM-as-judge), retrieval relevance, RAG groundedness, citation heuristic
- **Results**: correctness 1.00, retrieval_relevance 0.92, groundedness 0.75, cites_sources 1.00
- **Pairwise**: Gemini Flash vs Flash-Lite side-by-side comparison in LangSmith UI

## APIs Used (All Free Tier)
1. **Google Gemini API (Google AI Studio)** — free tier, no credit card required
   - `gemini-2.5-flash` — heavy reasoning and answer synthesis
   - `gemini-2.5-flash-lite` — fast, cheap routine steps and evaluation
   - `gemini-embedding-001` — document and query embeddings
2. **DuckDuckGo Search** — completely keyless, no API key required (fallback web search)
3. **Tavily Search API** — optional, free tier available (better web search quality)
4. **LangSmith** — optional, free tier for tracing and evaluation

## Key Engineering Decisions
- **`create_agent` over hand-rolled StateGraph**: The ReAct loop is the right abstraction; avoids boilerplate while staying fully traceable and streamable.
- **SSE over WebSockets**: Unidirectional server→client data flow; SSE auto-reconnects and needs no extra protocol. Frontend uses `fetch` + `ReadableStream` (not `EventSource`) to POST a JSON body.
- **Custom channel for sources**: Tool results are emitted on LangGraph's `custom` channel so they arrive independently of the tool's text output — enabling real-time citation card rendering.
- **Graceful degradation**: DuckDuckGo fallback means web search works with zero API keys.

## How to Run
### Requirements
- Python 3.12
- Node.js 18+
- `uv` (Python package manager)
- Google AI Studio API key (free at aistudio.google.com)

### Start Backend
```bash
cd agentic-rag-assistant
uv run uvicorn rag_agent.api:app --reload
# Runs on http://localhost:8000
```

### Start Frontend
```bash
cd frontend
npm run dev
# Runs on http://localhost:5173
```
