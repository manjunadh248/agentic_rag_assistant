"""Agent tools: document retrieval (RAG) and web search.

Both emit a ``sources`` payload on LangGraph's custom stream channel so the
frontend can render citation cards in real time.
"""

from __future__ import annotations

import uuid
from pathlib import Path

from langchain_core.tools import tool
from langgraph.config import get_stream_writer

from rag_agent.config import settings
from rag_agent.vectorstore import collection_count, get_vectorstore


def _emit_sources(tool_name: str, sources: list[dict]) -> None:
    """Best-effort push to the custom stream channel (no-op outside a run)."""
    try:
        writer = get_stream_writer()
    except Exception:
        return
    if writer is not None:
        writer({"kind": "sources", "tool": tool_name, "sources": sources})


def _source_id(prefix: str) -> tuple[str, str]:
    """Return a stable per-source ID and a compact model-facing citation label."""
    source_id = str(uuid.uuid4())
    return source_id, f"{prefix}-{source_id[:8]}"


@tool("retrieve_documents")
def retrieve_documents(query: str) -> str:
    """Search the user's private document collection for relevant passages.

    Use this for anything that might be answered by the ingested documents,
    including candidate resumes, personal profiles, documentation, or FAQs.
    """
    vs = get_vectorstore()
    total = collection_count()
    k = max(settings.retriever_k, min(8, total)) if total > 0 else settings.retriever_k

    query_lower = query.lower()
    is_personal_query = any(
        kw in query_lower
        for kw in [
            "name", "who am i", "who is", "author", "candidate", "whose",
            "contact", "email", "phone", "profile", "resume", "cv", "myself", "me"
        ]
    )

    retriever = vs.as_retriever(search_kwargs={"k": k})
    docs = retriever.invoke(query)

    if is_personal_query:
        # Also query candidate profile and header terms so author/name chunks are prioritized
        extra_docs = retriever.invoke("candidate name contact profile resume email author")
        seen_texts = {d.page_content for d in docs}
        for d in reversed(extra_docs):
            if d.page_content not in seen_texts:
                docs.insert(0, d)
                seen_texts.add(d.page_content)

    if not docs:
        return "No relevant passages found in the document collection."

    sources = []
    for d in docs:
        source_id, citation = _source_id("doc")
        sources.append(
            {
                "id": source_id,
                "citation": citation,
                "kind": "document",
                # Older persisted chunks can still carry full local paths. Never expose
                # those paths in the browser; a source title should be the filename.
                "title": Path(str(d.metadata.get("source", "document"))).name,
                "snippet": d.page_content[:300],
                "score": d.metadata.get("score"),
            }
        )
    _emit_sources("retrieve_documents", sources)

    return "\n\n".join(
        f"[{source['citation']}] (source: {source['title']})\n{doc.page_content}"
        for source, doc in zip(sources, docs, strict=True)
    )


def _build_web_search_tool():
    """Tavily when a key is present, otherwise keyless DuckDuckGo."""
    if settings.tavily_api_key:
        from langchain_tavily import TavilySearch

        _tavily = TavilySearch(max_results=5)

        @tool("web_search")
        def web_search(query: str) -> str:
            """Search the public web for current or external information."""
            result = _tavily.invoke({"query": query})
            results = result.get("results", []) if isinstance(result, dict) else []
            sources = []
            for r in results:
                source_id, citation = _source_id("web")
                sources.append(
                    {
                        "id": source_id,
                        "citation": citation,
                        "kind": "web",
                        "title": r.get("title", r.get("url", "result")),
                        "url": r.get("url"),
                        "snippet": (r.get("content") or "")[:300],
                        "score": r.get("score"),
                    }
                )
            _emit_sources("web_search", sources)
            if not sources:
                return "No web results found."
            return "\n\n".join(
                f"[{s['citation']}] {s['title']} ({s.get('url')})\n{s['snippet']}"
                for s in sources
            )

        return web_search

    # Keyless fallback
    from langchain_community.tools import DuckDuckGoSearchResults

    _ddg = DuckDuckGoSearchResults(output_format="list")

    @tool("web_search")
    def web_search(query: str) -> str:
        """Search the public web for current or external information."""
        try:
            results = _ddg.invoke(query)
        except Exception as exc:  # rate limits etc. — degrade gracefully
            return f"Web search temporarily unavailable: {exc}"
        results = results if isinstance(results, list) else []
        sources = []
        for r in results:
            source_id, citation = _source_id("web")
            sources.append(
                {
                    "id": source_id,
                    "citation": citation,
                    "kind": "web",
                    "title": r.get("title", r.get("link", "result")),
                    "url": r.get("link"),
                    "snippet": (r.get("snippet") or "")[:300],
                }
            )
        _emit_sources("web_search", sources)
        if not sources:
            return "No web results found."
        return "\n\n".join(
            f"[{s['citation']}] {s['title']} ({s.get('url')})\n{s['snippet']}"
            for s in sources
        )

    return web_search


def build_tools() -> list:
    return [retrieve_documents, _build_web_search_tool()]
