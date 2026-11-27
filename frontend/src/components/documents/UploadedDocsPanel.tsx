import { useState } from "react";
import { FileText, Files, Loader2, Plus, Trash2, Upload } from "lucide-react";
import type { IndexedDocument } from "@/lib/api";

interface UploadedDocsPanelProps {
  documents: IndexedDocument[];
  onUploadClick?: () => void;
  onDeleteDocument?: (name: string) => Promise<void> | void;
}

export function UploadedDocsPanel({
  documents,
  onUploadClick,
  onDeleteDocument,
}: UploadedDocsPanelProps) {
  const [deletingName, setDeletingName] = useState<string | null>(null);

  const handleDelete = async (name: string) => {
    if (!onDeleteDocument) return;
    setDeletingName(name);
    try {
      await onDeleteDocument(name);
    } finally {
      setDeletingName(null);
    }
  };

  return (
    <section className="rounded-xl border border-border bg-surface p-4">
      <header className="mb-3 flex items-center justify-between">
        <div className="flex items-center gap-2">
          <Files className="h-4 w-4 text-accent" />
          <h2 className="text-sm font-semibold">Uploaded Documents</h2>
          <span className="rounded-full bg-surface-2 px-2 py-0.5 text-xs text-muted">
            {documents.length}
          </span>
        </div>
        {onUploadClick && (
          <button
            onClick={onUploadClick}
            className="inline-flex items-center gap-1 rounded-md border border-border bg-surface-2 px-2 py-1 text-xs font-medium text-fg hover:bg-border transition-colors"
            title="Upload new documents"
          >
            <Plus className="h-3 w-3" />
            Upload
          </button>
        )}
      </header>

      {documents.length === 0 ? (
        <div className="flex flex-col items-center justify-center rounded-lg border border-dashed border-border py-6 text-center">
          <Upload className="mb-1.5 h-6 w-6 text-muted" />
          <p className="text-xs text-muted">No documents uploaded yet.</p>
          {onUploadClick && (
            <button
              onClick={onUploadClick}
              className="mt-2 text-xs font-medium text-accent hover:underline"
            >
              Upload documents
            </button>
          )}
        </div>
      ) : (
        <div className="flex flex-col gap-1.5 max-h-[260px] overflow-y-auto pr-1">
          {documents.map((doc) => {
            const isPdf = doc.name.toLowerCase().endsWith(".pdf");
            const isDeleting = deletingName === doc.name;
            return (
              <div
                key={doc.name}
                className="group flex items-center justify-between gap-2 rounded-lg border border-border/80 bg-bg/50 p-2 text-xs transition-colors hover:border-accent/50 hover:bg-surface-2/60"
              >
                <div className="flex items-center gap-2 min-w-0 flex-1">
                  <FileText
                    className={`h-4 w-4 shrink-0 ${
                      isPdf ? "text-danger" : "text-accent"
                    }`}
                  />
                  <span
                    className="truncate font-medium text-fg"
                    title={doc.name}
                  >
                    {doc.name}
                  </span>
                </div>
                <div className="flex items-center gap-1.5 shrink-0">
                  <span className="rounded bg-surface-2 px-1.5 py-0.5 text-[10px] text-muted group-hover:text-fg">
                    {doc.chunks} {doc.chunks === 1 ? "chunk" : "chunks"}
                  </span>
                  {onDeleteDocument && (
                    <button
                      onClick={() => handleDelete(doc.name)}
                      disabled={isDeleting}
                      className="opacity-0 group-hover:opacity-100 p-1 text-muted hover:text-danger rounded hover:bg-surface-2 transition-all disabled:opacity-50"
                      title={`Remove ${doc.name}`}
                    >
                      {isDeleting ? (
                        <Loader2 className="h-3 w-3 animate-spin" />
                      ) : (
                        <Trash2 className="h-3 w-3" />
                      )}
                    </button>
                  )}
                </div>
              </div>
            );
          })}
        </div>
      )}
    </section>
  );
}
