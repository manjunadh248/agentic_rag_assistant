import json

import pytest
from langchain_core.messages import AIMessageChunk

from rag_agent.streaming import agent_event_stream


class _FakeAgent:
    async def astream(self, _input, *, config, stream_mode):
        assert config["configurable"]["thread_id"] == "thread-1"
        assert stream_mode == ["messages", "updates", "custom"]
        yield "messages", (AIMessageChunk(content="A cited answer [1]."), {"langgraph_node": "model"})
        yield "custom", {
            "kind": "sources",
            "tool": "retrieve_documents",
            "sources": [
                {
                    "id": "source-1",
                    "citation": "doc-a1b2c3d4",
                    "kind": "document",
                    "title": "faq.md",
                    "snippet": "evidence",
                }
            ],
        }


@pytest.mark.asyncio
async def test_research_mode_emits_graph_events() -> None:
    events = [
        event
        async for event in agent_event_stream(
            _FakeAgent(), message="question", thread_id="thread-1", mode="research"
        )
    ]
    names = [event["event"] for event in events]

    assert names[1] == "planning"
    assert "research_complete" in names
    assert names[-1] == "end"


@pytest.mark.asyncio
async def test_agent_event_stream_emits_token_sources_and_end() -> None:
    events = [
        event
        async for event in agent_event_stream(
            _FakeAgent(), message="question", thread_id="thread-1"
        )
    ]
    payloads = [(event["event"], json.loads(event["data"])) for event in events]

    assert payloads[0] == ("start", {"thread_id": "thread-1"})
    assert ("token", {"thread_id": "thread-1", "delta": "A cited answer [1].", "node": "model"}) in payloads
    assert payloads[-2][0] == "sources"
    assert payloads[-1] == ("end", {"thread_id": "thread-1"})
