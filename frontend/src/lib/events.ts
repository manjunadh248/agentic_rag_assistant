// SSE event contract — mirrors src/rag_agent/streaming.py

export type StepStatus = "running" | "done" | "error";

export interface Source {
  id: string;
  citation: string;
  kind: "document" | "web";
  title: string;
  url?: string;
  snippet: string;
  score?: number | null;
  reliability_score?: number;
  freshness_score?: number;
  published_at?: string;
  updated_at?: string;
}

export interface Claim {
  id: string;
  text: string;
  confidence: number;
  status: "supported" | "uncertain" | "conflicted";
  evidence_ids: string[];
  contradiction_ids: string[];
}

export interface Evidence {
  id: string;
  source_id: string;
  text: string;
  source_type: "document" | "web";
  relevance_score: number;
  reliability_score: number;
  freshness_score: number;
  citation: string;
}

export interface Contradiction {
  id: string;
  claim_a: string;
  claim_b: string;
  conflict_type: string;
  severity: "low" | "medium" | "high";
  resolution?: string | null;
}

export interface ConfidenceBreakdown {
  confidence: number;
  confidence_level: "low" | "medium" | "high";
  evidence_strength: number;
  source_reliability: number;
  freshness: number;
  agreement: number;
  citation_coverage: number;
  supporting_evidence: number;
  contradicting_evidence: number;
}

export interface ResearchGraph {
  claims: Claim[];
  evidence: Evidence[];
  contradictions: Contradiction[];
  confidence: ConfidenceBreakdown;
}

export type AgentEvent =
  | { type: "start"; thread_id: string }
  | { type: "token"; thread_id: string; delta: string; node?: string }
  | { type: "tool_start"; thread_id: string; id: string; tool: string; args?: unknown }
  | {
      type: "tool_end";
      thread_id: string;
      id: string;
      tool: string;
      ok: boolean;
      result_preview?: string;
    }
  | { type: "sources"; thread_id: string; tool: string; sources: Source[] }
  | { type: "planning"; thread_id: string; mode: ResearchMode }
  | { type: "claim_detected"; thread_id: string; claim: Claim }
  | { type: "evidence_linked"; thread_id: string; claim_id: string; evidence_id: string }
  | { type: "contradiction_detected"; thread_id: string; contradiction: Contradiction }
  | { type: "confidence_updated"; thread_id: string; confidence: ConfidenceBreakdown }
  | { type: "research_complete"; thread_id: string; mode: ResearchMode; graph: ResearchGraph }
  | { type: "error"; thread_id: string; message: string; fatal?: boolean }
  | { type: "end"; thread_id: string };

export type ResearchMode = "quick" | "research" | "deep";
