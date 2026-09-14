"""The LangGraph agent: an agentic RAG + web-search loop via create_agent."""

from __future__ import annotations

from langchain.agents import create_agent

from rag_agent.llms import heavy_model
from rag_agent.tools import build_tools

SYSTEM_PROMPT = """You are a meticulous research assistant.

Plan before you act, then use your tools to gather evidence:
- `retrieve_documents` — search the user's PRIVATE document collection.
- `web_search` — search the PUBLIC web for current events or external facts.

Required search strategy:
1. For every question, call `retrieve_documents` first. Private documents take
   precedence over similarly named public products, companies, or concepts.
2. Use the document results when they answer the question. If they are missing,
   incomplete, or clearly irrelevant, then call `web_search` to supplement them.
3. Never replace a relevant private-document answer with an unrelated web result.

You may call tools multiple times and combine both sources. When the document
collection and the web disagree, say so explicitly.

Always write the final answer with the exact bracketed source references returned
by the tools, such as [doc-a1b2c3d4] or [web-e5f6a7b8]. The UI renders those as
numbered citation chips. Cite only sources you actually used. If you could not
find relevant evidence, say so honestly rather than guessing."""


def build_agent(checkpointer=None):
    """Return a compiled LangGraph agent.

    The returned graph is automatically traced by LangSmith (via env) and
    streamable through ``astream(stream_mode=[...])``.
    """
    return create_agent(
        model=heavy_model(),
        tools=build_tools(),
        system_prompt=SYSTEM_PROMPT,
        checkpointer=checkpointer,
    )
