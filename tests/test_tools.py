from langchain_core.documents import Document

import rag_agent.tools as tools


class _Retriever:
    def invoke(self, query: str) -> list[Document]:
        assert query == "How does Aurora authenticate?"
        return [
            Document(
                page_content="Aurora uses mTLS plus OIDC.",
                metadata={"source": r"C:\temporary\uploads\aurora_faq.md"},
            )
        ]


class _VectorStore:
    def as_retriever(self, *, search_kwargs: dict) -> _Retriever:
        assert search_kwargs["k"] > 0
        return _Retriever()


def test_retrieve_documents_uses_safe_filename_for_citations(monkeypatch) -> None:
    emitted: list[tuple[str, list[dict]]] = []
    monkeypatch.setattr(tools, "get_vectorstore", lambda: _VectorStore())
    monkeypatch.setattr(tools, "_emit_sources", lambda name, sources: emitted.append((name, sources)))

    answer = tools.retrieve_documents.invoke({"query": "How does Aurora authenticate?"})

    assert "(source: aurora_faq.md)" in answer
    assert "[doc-" in answer
    assert emitted[0][0] == "retrieve_documents"
    source = emitted[0][1][0]
    assert source["citation"].startswith("doc-")
    assert source["title"] == "aurora_faq.md"
