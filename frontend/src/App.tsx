import { useEffect, useState } from "react";
import { Activity, Database, FlaskConical, Radio } from "lucide-react";
import { useAgentStream } from "@/hooks/useAgentStream";
import { fetchHealth, fetchDocuments, deleteDocument, type Health, type IndexedDocument } from "@/lib/api";
import { AppShell } from "@/components/layout/AppShell";
import { ChatPanel } from "@/components/chat/ChatPanel";
import { ActivityTimeline } from "@/components/agent/ActivityTimeline";
import { SourcesPanel } from "@/components/sources/SourcesPanel";
import { EvidenceGraphPanel } from "@/components/research/EvidenceGraphPanel";
import { ResearchOverview } from "@/components/research/ResearchOverview";
import { UploadedDocsPanel } from "@/components/documents/UploadedDocsPanel";
import { UploadDialog } from "@/components/upload/UploadDialog";
import type { ResearchMode } from "@/lib/events";

function HealthBadge({ health }: { health: Health | null }) {
  if (!health) return null;
  return (
    <div className="hidden items-center gap-3 rounded-lg border border-border bg-surface px-3 py-1.5 text-xs text-muted sm:flex">
      <span className="inline-flex items-center gap-1">
        <Database className="h-3.5 w-3.5" />
        {health.documents_indexed} chunks
      </span>
      <span className="inline-flex items-center gap-1">
        <Activity className="h-3.5 w-3.5" />
        {health.web_backend}
      </span>
      {health.langsmith_tracing && (
        <span className="rounded bg-ok/15 px-1.5 py-0.5 text-ok">tracing on</span>
      )}
    </div>
  );
}

export default function App() {
  const stream = useAgentStream();
  const [health, setHealth] = useState<Health | null>(null);
  const [documents, setDocuments] = useState<IndexedDocument[]>([]);
  const [uploadDialogOpen, setUploadDialogOpen] = useState(false);
  const [mode, setMode] = useState<ResearchMode>("research");

  const navigateTo = (section: "research" | "sources" | "uploaded-docs" | "history") => {
    if (section === "history") {
      // History storage is not available yet; keep the control responsive.
      return;
    }
    document.getElementById(section)?.scrollIntoView({ behavior: "smooth", block: "start" });
  };

  const refreshData = () => {
    fetchHealth().then(setHealth).catch(() => {});
    fetchDocuments().then(setDocuments).catch(() => {});
  };

  const handleDeleteDocument = async (name: string) => {
    try {
      await deleteDocument(name);
      refreshData();
    } catch (e) {
      console.error("Failed to delete document", e);
    }
  };

  useEffect(() => {
    refreshData();
  }, []);

  return (
    <>
      <AppShell
        sidebar={
          <div className="flex h-full flex-col gap-5 text-sm">
            <div>
              <p className="text-base font-semibold">EvidenceGraph</p>
              <p className="mt-1 text-xs text-muted">Research with traceable evidence.</p>
            </div>
            <nav className="space-y-1 text-xs text-muted" aria-label="Workspace sections">
              <button
                onClick={() => navigateTo("research")}
                className="block w-full rounded-md bg-accent/10 px-2 py-1.5 text-left text-accent"
              >
                Research
              </button>
              <button
                onClick={() => navigateTo("uploaded-docs")}
                className="flex w-full items-center justify-between rounded-md px-2 py-1.5 text-left hover:bg-surface-2"
              >
                <span>Documents</span>
                <span className="rounded bg-surface-2 px-1 text-[10px] text-muted">
                  {documents.length}
                </span>
              </button>
              <button
                onClick={() => navigateTo("sources")}
                className="block w-full rounded-md px-2 py-1.5 text-left hover:bg-surface-2"
              >
                Sources
              </button>
              <button
                onClick={() => navigateTo("history")}
                className="block w-full rounded-md px-2 py-1.5 text-left hover:bg-surface-2"
                disabled
              >
                History <span className="ml-1 text-[10px]">soon</span>
              </button>
            </nav>
            <div>
              <p className="mb-2 text-[10px] font-semibold uppercase tracking-wide text-muted">
                Research mode
              </p>
              <div className="space-y-1">
                {(["quick", "research", "deep"] as ResearchMode[]).map((value) => (
                  <button
                    key={value}
                    onClick={() => setMode(value)}
                    className={`flex w-full items-center gap-2 rounded-md px-2 py-1.5 text-left text-xs ${
                      mode === value ? "bg-accent/10 text-accent" : "text-muted hover:bg-surface-2"
                    }`}
                  >
                    <span
                      className={`h-1.5 w-1.5 rounded-full ${
                        mode === value ? "bg-accent" : "bg-border"
                      }`}
                    />
                    {value === "deep"
                      ? "Deep Research"
                      : value[0].toUpperCase() + value.slice(1)}
                  </button>
                ))}
              </div>
            </div>
            <div className="mt-auto space-y-2 border-t border-border pt-4 text-xs text-muted">
              <p className="flex items-center gap-2">
                <Radio className="h-3.5 w-3.5 text-ok" />
                Agent online
              </p>
              <p className="flex items-center gap-2">
                <Database className="h-3.5 w-3.5 text-ok" />
                Vector DB ready
              </p>
              <p className="flex items-center gap-2">
                <FlaskConical className="h-3.5 w-3.5 text-ok" />
                Evidence checks ready
              </p>
            </div>
          </div>
        }
        health={<HealthBadge health={health} />}
        chat={
          <>
            <ResearchOverview graph={stream.graph} />
            <ChatPanel
              stream={{
                ...stream,
                send: (message: string) => stream.send(message, mode),
              }}
              onIngested={refreshData}
            />
          </>
        }
        inspector={
          <>
            <div id="uploaded-docs">
              <UploadedDocsPanel
                documents={documents}
                onUploadClick={() => setUploadDialogOpen(true)}
                onDeleteDocument={handleDeleteDocument}
              />
            </div>
            <EvidenceGraphPanel graph={stream.graph} />
            <ActivityTimeline
              timeline={stream.timeline}
              streaming={stream.status === "streaming"}
            />
            <SourcesPanel sources={stream.sources} />
          </>
        }
      />
      <UploadDialog
        open={uploadDialogOpen}
        onOpenChange={setUploadDialogOpen}
        onIngested={refreshData}
      />
    </>
  );
}
