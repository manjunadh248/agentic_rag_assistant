"""Translate LangGraph's astream output into a flat SSE event stream.

Stream modes used (astream yields ``(mode, chunk)`` tuples for a list):
- ``messages`` -> assistant token deltas              -> ``token`` events
- ``updates``  -> per-node results (tool calls/results) -> ``tool_start`` / ``tool_end``
- ``custom``   -> our retriever/web payloads            -> ``sources`` events
"""

from __future__ import annotations

import json
from typing import Any, AsyncIterator

from langchain_core.messages import AIMessage, AIMessageChunk, ToolMessage

from rag_agent.evidence import build_evidence_graph


def _sse(event: str, data: dict) -> dict:
    """Shape expected by sse_starlette.EventSourceResponse."""
    return {"event": event, "data": json.dumps(data, ensure_ascii=False)}


def _result_preview(content: Any, limit: int = 500) -> str:
    text = content if isinstance(content, str) else json.dumps(content, ensure_ascii=False)
    return text[:limit]


async def agent_event_stream(
    agent,
    message: str,
    thread_id: str,
    mode: str = "quick",
    is_disconnected=None,
) -> AsyncIterator[dict]:
    """Yield SSE event dicts for a single chat turn."""
    config = {"configurable": {"thread_id": thread_id}}
    seen_tool_starts: set[str] = set()
    collected_sources: list[dict] = []
    answer_parts: list[str] = []

    yield _sse("start", {"thread_id": thread_id})
    if mode != "quick":
        yield _sse("planning", {"thread_id": thread_id, "mode": mode})

    try:
        async for stream_mode, chunk in agent.astream(
            {"messages": [{"role": "user", "content": message}]},
            config=config,
            stream_mode=["messages", "updates", "custom"],
        ):
            if is_disconnected is not None and await is_disconnected():
                break

            if stream_mode == "messages":
                msg, meta = chunk
                if isinstance(msg, AIMessageChunk):
                    text = msg.text  # concatenates text blocks, ignores reasoning
                    if text:
                        answer_parts.append(text)
                        yield _sse(
                            "token",
                            {
                                "thread_id": thread_id,
                                "delta": text,
                                "node": meta.get("langgraph_node", ""),
                            },
                        )

            elif stream_mode == "updates":
                for node_name, node_update in (chunk or {}).items():
                    messages = (node_update or {}).get("messages", []) or []
                    for m in messages:
                        # model node decided to call tools
                        if isinstance(m, AIMessage) and m.tool_calls:
                            for tc in m.tool_calls:
                                tc_id = tc.get("id") or tc.get("name", "")
                                if tc_id in seen_tool_starts:
                                    continue
                                seen_tool_starts.add(tc_id)
                                yield _sse(
                                    "tool_start",
                                    {
                                        "thread_id": thread_id,
                                        "id": tc_id,
                                        "tool": tc.get("name", ""),
                                        "args": tc.get("args", {}),
                                    },
                                )
                        # tools node returned a result
                        if isinstance(m, ToolMessage):
                            yield _sse(
                                "tool_end",
                                {
                                    "thread_id": thread_id,
                                    "id": m.tool_call_id,
                                    "tool": m.name or "",
                                    "ok": getattr(m, "status", "success") != "error",
                                    "result_preview": _result_preview(m.content),
                                },
                            )

            elif stream_mode == "custom":
                if isinstance(chunk, dict) and chunk.get("kind") == "sources":
                    sources = chunk.get("sources", [])
                    collected_sources.extend(sources)
                    yield _sse(
                        "sources",
                        {
                            "thread_id": thread_id,
                            "tool": chunk.get("tool", ""),
                            "sources": sources,
                        },
                    )

        if mode != "quick":
            graph = build_evidence_graph("".join(answer_parts), collected_sources)
            for claim in graph.claims:
                yield _sse("claim_detected", {"thread_id": thread_id, "claim": claim.model_dump()})
                for evidence_id in claim.evidence_ids:
                    yield _sse(
                        "evidence_linked",
                        {
                            "thread_id": thread_id,
                            "claim_id": claim.id,
                            "evidence_id": evidence_id,
                        },
                    )
            for contradiction in graph.contradictions:
                yield _sse(
                    "contradiction_detected",
                    {"thread_id": thread_id, "contradiction": contradiction.model_dump()},
                )
            yield _sse(
                "confidence_updated",
                {"thread_id": thread_id, "confidence": graph.confidence.model_dump()},
            )
            yield _sse(
                "research_complete",
                {"thread_id": thread_id, "graph": graph.model_dump(), "mode": mode},
            )

    except Exception as exc:  # surface as a fatal SSE error, don't 500 mid-stream
        yield _sse(
            "error",
            {"thread_id": thread_id, "message": str(exc), "fatal": True},
        )

    yield _sse("end", {"thread_id": thread_id})
