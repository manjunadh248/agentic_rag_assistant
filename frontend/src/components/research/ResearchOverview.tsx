import { AlertTriangle, CheckCircle2, Network, ShieldCheck } from "lucide-react";
import type { ResearchGraph } from "@/lib/events";

function percent(value: number) {
  return `${Math.round(value * 100)}%`;
}

export function ResearchOverview({ graph }: { graph?: ResearchGraph }) {
  if (!graph) return null;
  const confidence = graph.confidence;
  return (
    <section className="border-b border-border bg-surface/70 px-4 py-3">
      <div className="mx-auto grid max-w-5xl grid-cols-2 gap-2 sm:grid-cols-5">
        <Metric icon={<CheckCircle2 />} label="Claims" value={graph.claims.length} />
        <Metric icon={<Network />} label="Evidence" value={graph.evidence.length} />
        <Metric icon={<ShieldCheck />} label="Confidence" value={percent(confidence.confidence)} />
        <Metric icon={<AlertTriangle />} label="Conflicts" value={graph.contradictions.length} danger={graph.contradictions.length > 0} />
        <Metric label="Citations" value={percent(confidence.citation_coverage)} />
      </div>
    </section>
  );
}

function Metric({ icon, label, value, danger }: { icon?: React.ReactNode; label: string; value: number | string; danger?: boolean }) {
  return (
    <div className="flex items-center gap-2 rounded-lg border border-border bg-bg px-2.5 py-2">
      {icon && <span className={danger ? "text-danger" : "text-accent"}>{icon}</span>}
      <span className="min-w-0"><span className="block text-[10px] uppercase tracking-wide text-muted">{label}</span><strong className="text-sm">{value}</strong></span>
    </div>
  );
}
