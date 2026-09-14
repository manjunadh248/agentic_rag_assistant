"""Deterministic evidence graph analysis for streamed research results."""

from __future__ import annotations

import re
from datetime import datetime, timezone
from typing import Literal

from pydantic import BaseModel, Field


SourceKind = Literal["document", "web"]
ClaimStatus = Literal["supported", "uncertain", "conflicted"]


class Evidence(BaseModel):
    id: str
    source_id: str
    text: str
    source_type: SourceKind
    relevance_score: float = 0.0
    reliability_score: float = 0.0
    freshness_score: float = 0.5
    citation: str


class Claim(BaseModel):
    id: str
    text: str
    confidence: float = Field(ge=0.0, le=1.0)
    status: ClaimStatus
    evidence_ids: list[str] = Field(default_factory=list)
    contradiction_ids: list[str] = Field(default_factory=list)


class Contradiction(BaseModel):
    id: str
    claim_a: str
    claim_b: str
    conflict_type: str
    severity: Literal["low", "medium", "high"]
    resolution: str | None = None


class ConfidenceBreakdown(BaseModel):
    confidence: float = Field(ge=0.0, le=1.0)
    confidence_level: Literal["low", "medium", "high"]
    evidence_strength: float = Field(ge=0.0, le=1.0)
    source_reliability: float = Field(ge=0.0, le=1.0)
    freshness: float = Field(ge=0.0, le=1.0)
    agreement: float = Field(ge=0.0, le=1.0)
    citation_coverage: float = Field(ge=0.0, le=1.0)
    supporting_evidence: int = 0
    contradicting_evidence: int = 0


class ResearchGraph(BaseModel):
    claims: list[Claim] = Field(default_factory=list)
    evidence: list[Evidence] = Field(default_factory=list)
    contradictions: list[Contradiction] = Field(default_factory=list)
    confidence: ConfidenceBreakdown


_CITATION_RE = re.compile(r"\[([^\]]+)\]")
_SENTENCE_RE = re.compile(r"[^.!?]+(?:[.!?]|$)")
_NUMBER_RE = re.compile(r"\b\d+(?:\.\d+)?\b")


def _reliability(source: dict) -> float:
    explicit = source.get("reliability_score")
    if explicit is not None:
        return max(0.0, min(1.0, float(explicit)))
    if source.get("kind") == "document":
        return 0.9
    url = str(source.get("url") or "")
    return 0.8 if url.startswith("https://") else 0.55


def _freshness(source: dict) -> float:
    raw = source.get("updated_at") or source.get("published_at")
    if not raw:
        return 0.5
    try:
        date = datetime.fromisoformat(str(raw).replace("Z", "+00:00"))
    except ValueError:
        return 0.5
    age_days = max(0, (datetime.now(timezone.utc) - date).days)
    return max(0.1, min(1.0, 1.0 - age_days / 3650))


def build_evidence_graph(answer: str, sources: list[dict]) -> ResearchGraph:
    """Build only relationships supported by citations in the final answer."""
    source_by_citation = {str(source.get("citation")): source for source in sources}
    evidence: list[Evidence] = []
    for source in sources:
        citation = str(source.get("citation", ""))
        evidence.append(
            Evidence(
                id=f"E{len(evidence) + 1}",
                source_id=str(source.get("id", "")),
                text=str(source.get("snippet", "")),
                source_type=source.get("kind", "web"),
                relevance_score=float(source.get("score") or 0.0),
                reliability_score=_reliability(source),
                freshness_score=_freshness(source),
                citation=citation,
            )
        )

    evidence_by_citation = {item.citation: item for item in evidence}
    claims: list[Claim] = []
    for sentence in _SENTENCE_RE.findall(answer):
        citations = [c for c in _CITATION_RE.findall(sentence) if c in source_by_citation]
        if not citations:
            continue
        linked = [evidence_by_citation[c] for c in citations]
        claims.append(
            Claim(
                id=f"C{len(claims) + 1}",
                text=sentence.strip(),
                confidence=min(1.0, 0.55 + 0.1 * len(linked)),
                status="supported",
                evidence_ids=[item.id for item in linked],
            )
        )

    contradictions: list[Contradiction] = []
    for index, left in enumerate(claims):
        left_numbers = _NUMBER_RE.findall(left.text)
        if not left_numbers:
            continue
        for right in claims[index + 1 :]:
            right_numbers = _NUMBER_RE.findall(right.text)
            if not right_numbers or left_numbers == right_numbers:
                continue
            contradiction = Contradiction(
                id=f"X{len(contradictions) + 1}",
                claim_a=left.id,
                claim_b=right.id,
                conflict_type="numerical_conflict",
                severity="high",
            )
            contradictions.append(contradiction)
            left.contradiction_ids.append(contradiction.id)
            right.contradiction_ids.append(contradiction.id)
            left.status = right.status = "conflicted"

    cited_sentences = len(claims)
    total_sentences = len([s for s in _SENTENCE_RE.findall(answer) if s.strip()])
    coverage = cited_sentences / total_sentences if total_sentences else 0.0
    supporting = sum(len(claim.evidence_ids) for claim in claims)
    average = lambda values: sum(values) / len(values) if values else 0.0
    evidence_strength = average([min(1.0, 0.5 + item.relevance_score / 2) for item in evidence])
    reliability = average([item.reliability_score for item in evidence])
    freshness = average([item.freshness_score for item in evidence])
    agreement = max(0.0, 1.0 - len(contradictions) / max(1, len(claims)))
    confidence = (evidence_strength + reliability + freshness + agreement + coverage) / 5
    level = "high" if confidence >= 0.75 else "medium" if confidence >= 0.5 else "low"
    return ResearchGraph(
        claims=claims,
        evidence=evidence,
        contradictions=contradictions,
        confidence=ConfidenceBreakdown(
            confidence=confidence,
            confidence_level=level,
            evidence_strength=evidence_strength,
            source_reliability=reliability,
            freshness=freshness,
            agreement=agreement,
            citation_coverage=coverage,
            supporting_evidence=supporting,
            contradicting_evidence=len(contradictions),
        ),
    )