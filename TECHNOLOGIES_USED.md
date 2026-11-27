# Technologies Used in EvidenceGraph

EvidenceGraph is an advanced Agentic RAG Assistant built using a modern, scalable, and highly observable technology stack. Below is a detailed breakdown of the technologies used and how they function within the system.

## 1. Agent & Orchestration Layer

### LangGraph (v1.2)
- **What it is:** A library for building stateful, multi-actor applications with LLMs.
- **How it's used:** It powers the core "ReAct" (Reasoning and Acting) loop of the agent. Instead of a linear, fixed chain of execution, LangGraph allows the agent to iteratively loop between deciding what to do (using the LLM) and acting on it (using tools like web search or document retrieval). It compiles this cyclic graph and manages the state (`AsyncSqliteSaver` is used for thread-level memory so the agent remembers the context of the conversation).

### LangChain (v1.3)
- **What it is:** A framework for developing applications powered by language models.
- **How it's used:** It provides the underlying abstractions for tools, document loaders, text splitters (`RecursiveCharacterTextSplitter`), and wrappers around the LLMs and vector stores, making it easier to integrate these discrete components into the LangGraph flow.

## 2. Large Language Models (LLMs)

### Google Gemini (gemini-2.5-flash & gemini-2.5-flash-lite)
- **What it is:** Google's multimodal AI models.
- **How it's used:** 
  - **Flash Lite:** Used for routine, fast steps like deciding which tool to call next or extracting simple claims.
  - **Flash (Heavy):** Used for deep synthesis, planning, and generating the final comprehensive answer.

### Gemini Embeddings (gemini-embedding-001)
- **What it is:** A model that converts text into high-dimensional numerical vectors.
- **How it's used:** It converts ingested documents into vector embeddings so that they can be stored and queried based on semantic similarity.

## 3. Retrieval & Data Storage

### Chroma (v1.5)
- **What it is:** An open-source, AI-native embedding database (Vector Store).
- **How it's used:** It stores the embedded document chunks locally. When the user asks a question, the question is converted to an embedding, and Chroma is queried to retrieve the `k` most semantically relevant chunks (RAG).

### Tavily / DuckDuckGo
- **What it is:** Web search APIs.
- **How it's used:** As a tool for the agent to fetch real-time, public information from the web. Tavily is optimized for LLMs, and DuckDuckGo acts as a keyless fallback.

## 4. Backend & API Layer

### FastAPI (Python 3.12)
- **What it is:** A modern, fast web framework for building APIs with Python.
- **How it's used:** It exposes the REST API endpoints (`/api/health`, `/api/ingest`, `/api/chat/stream`). 
- **Streaming (SSE):** It uses `sse-starlette` to bridge LangGraph's asynchronous stream into Server-Sent Events (SSE). This allows the backend to stream token deltas, tool status, and evidence graph analysis in real-time to the frontend.

### uv
- **What it is:** An extremely fast Python package installer and resolver.
- **How it's used:** Used for dependency management and running the Python backend.

## 5. Observability & Evaluation

### LangSmith (v0.8)
- **What it is:** A unified platform for debugging, testing, evaluating, and monitoring LLM applications.
- **How it's used:** It automatically traces every LLM call, tool execution, and graph step, capturing latency and token usage. It is also used to run the evaluation suite (`evals/`), comparing the agent's performance on correctness, groundedness, and source citation against a baseline dataset.

## 6. Frontend UI

### React 19 & TypeScript 6
- **What it is:** A JavaScript library for building user interfaces, strongly typed with TS.
- **How it's used:** It powers the interactive workspace. It consumes the SSE stream via a custom hook (`useAgentStream`), maintaining the complex state of the running timeline, updating answer tokens live, and rendering source citations.

### Tailwind CSS (v4)
- **What it is:** A utility-first CSS framework.
- **How it's used:** Provides the styling for the application, including the responsive layout, modern aesthetic, and native dark mode support.

### Vite (v8)
- **What it is:** A next-generation frontend tooling and bundler.
- **How it's used:** Serves as the fast development server and builds the optimized production frontend bundle.

## 7. Infrastructure & Delivery

### Docker & Docker Compose
- **What it is:** Containerization platforms.
- **How it's used:** Docker packages the frontend and backend into isolated containers. Docker Compose orchestrates them, bringing up both the API and a single-origin Nginx proxy (which serves the built UI and proxies `/api` to the backend) with a single `docker compose up` command.
