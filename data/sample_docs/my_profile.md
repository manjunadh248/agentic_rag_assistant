# About Me — Manjunadh

I am Manjunadh, an aspiring AI/ML Engineer and Full-Stack Developer passionate about building intelligent, production-ready applications using modern LLM frameworks and agentic systems.

## Skills

### AI / Machine Learning
- **LangChain & LangGraph** — building agentic RAG pipelines, multi-tool ReAct agents, and custom streaming workflows
- **Google Gemini APIs** — Gemini Flash, Gemini Flash-Lite, and Gemini Embedding models via Google AI Studio (free tier)
- **Vector Databases** — Chroma, FAISS; semantic retrieval and hybrid search
- **LangSmith** — LLM observability, tracing, evaluation suites (LLM-as-judge, RAG groundedness, retrieval relevance)
- **Embeddings** — `gemini-embedding-001`, sentence transformers, semantic chunking strategies
- **Prompt Engineering** — system prompts, few-shot examples, chain-of-thought, ReAct reasoning

### Backend Development
- **Python 3.12** — async/await, pydantic, FastAPI, uvicorn, uv package manager
- **FastAPI** — REST APIs, Server-Sent Events (SSE), multipart file upload, middleware, lifespan management
- **Databases** — SQLite (AsyncSqliteSaver), ChromaDB (vector store), PostgreSQL basics

### Frontend Development
- **React 19** — functional components, hooks, useReducer state machines
- **TypeScript** — strict typing, generics, utility types
- **Vite + Tailwind CSS v4** — modern build tooling, design tokens, dark mode
- **Streaming UIs** — `fetch` + `ReadableStream` SSE consumers, real-time token rendering

### DevOps & Tools
- **Docker & Docker Compose** — multi-service containerization, nginx reverse proxy
- **Git & GitHub** — version control, branching, CI/CD basics
- **uv** — fast Python package and project manager

## Projects

### Agentic RAG Assistant (this project)
A full-stack production-grade agentic RAG system. Key features:
- LangGraph `create_agent` ReAct loop with per-thread SQLite memory
- Dual retrieval: private Chroma vector store + live web search (DuckDuckGo / Tavily)
- Multi-channel SSE streaming: tokens, tool start/end, and cited sources streamed in real-time
- React 19 UI with live agent activity timeline, citation chips, drag-and-drop document upload, dark mode
- LangSmith evaluation suite: correctness 1.00, retrieval relevance 0.92, groundedness 0.75, citation score 1.00
- Fully containerized with Docker Compose

**Technologies**: Python, FastAPI, LangGraph, LangChain, Google Gemini, ChromaDB, React, TypeScript, Tailwind v4, Docker

## Education
- Currently studying Computer Science / AI Engineering
- Self-taught in practical LLM engineering, agentic systems, and full-stack development

## Contact
- GitHub: manjunadh248
- Open to internships and entry-level roles in AI/ML Engineering and Full-Stack Development
