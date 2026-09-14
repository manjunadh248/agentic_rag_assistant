import { AlertTriangle, CircleDot, FileText, Network } from "lucide-react";
import type { Claim, Evidence, ResearchGraph } from "@/lib/events";

export function EvidenceGraphPanel({ graph, onSelect }: { graph?: ResearchGraph; onSelect?: (item: Claim | Evidence) => void }) {
  if (!graph) {
    return <section className="rounded-xl border border-border bg-surface p-4 text-xs text-muted">The evidence graph will appear after a Research or Deep Research run.</section>;
  }
  return (
    <section className="rounded-xl border border-border bg-surface p-4">
      <header className="mb-3 flex items-center gap-2"><Network className="h-4 w-4 text-accent" /><h2 className="text-sm font-semibold">Evidence graph</h2><span className="ml-auto text-[11px] text-muted">{graph.claims.length} claims · {graph.evidence.length} evidence</span></header>
      <div className="grid gap-3 sm:grid-cols-[1fr_auto_1fr]">
        <div className="space-y-2">
          <p className="text-[10px] font-semibold uppercase tracking-wide text-muted">Claims</p>
          {graph.claims.map((claim) => <button key={claim.id} onClick={() => onSelect?.(claim)} className="flex w-full items-start gap-2 rounded-lg border border-border bg-bg p-2 text-left hover:border-accent"><CircleDot className="mt-0.5 h-3.5 w-3.5 shrink-0 text-accent" /><span className="text-xs">{claim.text}<span className="mt-1 block text-[10px] text-muted">{Math.round(claim.confidence * 100)}% confidence · {claim.status}</span></span></button>)}
        </div>
        <div className="hidden items-center justify-center text-border sm:flex"><span className="text-2xl">→</span></div>
        <div className="space-y-2">
          <p className="text-[10px] font-semibold uppercase tracking-wide text-muted">Evidence</p>
          {graph.evidence.map((item) => <button key={item.id} onClick={() => onSelect?.(item)} className="flex w-full items-start gap-2 rounded-lg border border-border bg-bg p-2 text-left hover:border-accent"><FileText className="mt-0.5 h-3.5 w-3.5 shrink-0 text-ok" /><span className="text-xs"><span className="block font-medium">{item.citation}</span><span className="line-clamp-2 text-muted">{item.text}</span><span className="mt-1 block text-[10px] text-muted">Reliability {Math.round(item.reliability_score * 100)}% · Freshness {Math.round(item.freshness_score * 100)}%</span></span></button>)}
        </div>
      </div>
      {graph.contradictions.length > 0 && <div className="mt-3 border-t border-border pt-3"><p className="mb-2 flex items-center gap-1.5 text-[10px] font-semibold uppercase tracking-wide text-danger"><AlertTriangle className="h-3.5 w-3.5" />Contradictions detected</p>{graph.contradictions.map((item) => <div key={item.id} className="rounded-lg border border-danger/30 bg-danger/5 p-2 text-xs"><strong>{item.id}</strong> {item.conflict_type.replaceAll("_", " ")} · {item.severity} severity</div>)}</div>}
    </section>
  );
}
