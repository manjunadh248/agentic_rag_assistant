from rag_agent.evidence import build_evidence_graph


def test_claims_only_link_to_cited_sources() -> None:
    graph = build_evidence_graph(
        "Aurora uses mTLS [doc-a]. This uncited sentence must not become a claim.",
        [{"id": "source-a", "citation": "doc-a", "kind": "document", "snippet": "mTLS is required."}],
    )

    assert len(graph.claims) == 1
    assert graph.claims[0].evidence_ids == ["E1"]
    assert graph.confidence.citation_coverage == 0.5


def test_numeric_claims_create_explicit_contradiction() -> None:
    graph = build_evidence_graph(
        "The policy allows 3 days [doc-a]. The newer policy allows 2 days [doc-b].",
        [
            {"id": "a", "citation": "doc-a", "kind": "document", "snippet": "3 days"},
            {"id": "b", "citation": "doc-b", "kind": "document", "snippet": "2 days"},
        ],
    )

    assert len(graph.contradictions) == 1
    assert graph.contradictions[0].conflict_type == "numerical_conflict"
    assert all(claim.status == "conflicted" for claim in graph.claims)


def test_reliability_and_freshness_are_bounded() -> None:
    graph = build_evidence_graph(
        "A fact [web-a].",
        [{"id": "a", "citation": "web-a", "kind": "web", "snippet": "fact", "url": "https://example.com"}],
    )

    assert 0 <= graph.confidence.source_reliability <= 1
    assert 0 <= graph.confidence.freshness <= 1
    assert 0 <= graph.confidence.confidence <= 1
