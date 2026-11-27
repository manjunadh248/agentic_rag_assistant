export interface Health {
  status: string;
  model_fast: string;
  model_heavy: string;
  embedding_model: string;
  web_backend: string;
  langsmith_tracing: boolean;
  documents_indexed: number;
}

export interface IndexedDocument {
  name: string;
  chunks: number;
}

export async function fetchHealth(): Promise<Health> {
  const res = await fetch("/api/health");
  if (!res.ok) throw new Error(`health ${res.status}`);
  return res.json();
}

export async function fetchDocuments(): Promise<IndexedDocument[]> {
  const res = await fetch("/api/documents");
  if (!res.ok) throw new Error(`documents ${res.status}`);
  return res.json();
}

export async function deleteDocument(name: string): Promise<{ ok: boolean; deleted: number }> {
  const res = await fetch(`/api/documents/${encodeURIComponent(name)}`, { method: "DELETE" });
  if (!res.ok) throw new Error(`delete ${res.status}`);
  return res.json();
}

export interface IngestResult {
  chunks_added: number;
  files: string[];
}

export async function uploadDocuments(files: File[]): Promise<IngestResult> {
  const form = new FormData();
  for (const f of files) form.append("files", f);
  const res = await fetch("/api/ingest", { method: "POST", body: form });
  if (!res.ok) throw new Error(`ingest ${res.status}`);
  return res.json();
}
