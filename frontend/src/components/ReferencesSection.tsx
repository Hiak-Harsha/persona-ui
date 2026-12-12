"use client";

import { useEffect, useState } from "react";
import { apiRequest } from "@/lib/api";

interface ReferenceItem {
  id: string;
  title: string;
  source_type: string;
  category: string;
  processing_status: string;
  notes: string;
  dna?: {
    overall_confidence: number;
    color_system: Record<string, unknown>;
    typography_system: Record<string, unknown>;
    layout_system: Record<string, unknown>;
    observable_confidence: Record<string, number>;
  } | null;
}

export function ReferencesSection() {
  const [refs, setRefs] = useState<ReferenceItem[]>([]);
  const [selected, setSelected] = useState<ReferenceItem | null>(null);
  const [title, setTitle] = useState("");
  const [category, setCategory] = useState("developer_tool");
  const [description, setDescription] = useState("");
  const [file, setFile] = useState<File | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function loadRefs() {
    try {
      const data = await apiRequest<ReferenceItem[]>("/references");
      setRefs(data);
      if (data.length > 0 && !selected) setSelected(data[0]);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to load references");
    }
  }

  useEffect(() => {
    loadRefs();
  }, []);

  async function handleAddDescription(e: React.FormEvent) {
    e.preventDefault();
    setLoading(true);
    setError(null);
    try {
      const created = await apiRequest<ReferenceItem>("/references", {
        method: "POST",
        body: JSON.stringify({ title, category, description_text: description }),
      });
      setTitle("");
      setDescription("");
      await loadRefs();
      setSelected(created);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to create reference");
    } finally {
      setLoading(false);
    }
  }

  async function handleUploadScreenshot(e: React.FormEvent) {
    e.preventDefault();
    if (!file) return;
    setLoading(true);
    setError(null);
    try {
      const fd = new FormData();
      fd.append("title", title || file.name);
      fd.append("category", category);
      fd.append("file", file);
      const created = await apiRequest<ReferenceItem>("/references/upload", { method: "POST", body: fd }, true);
      setTitle("");
      setFile(null);
      await loadRefs();
      setSelected(created);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Screenshot upload failed");
    } finally {
      setLoading(false);
    }
  }

  async function handleUpdateTheme(themeMode: string) {
    if (!selected) return;
    try {
      await apiRequest(`/references/${selected.id}/dna`, {
        method: "PATCH",
        body: JSON.stringify({
          color_system: { theme_mode: themeMode },
          correction_note: "Manual user correction in Design DNA Explorer",
        }),
      });
      await loadRefs();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to update Design DNA");
    }
  }

  return (
    <div className="space-y-5">
      <div className="border-b border-[var(--pui-border)] pb-3">
        <h2 className="text-lg font-semibold">Reference Library & Design DNA Explorer</h2>
        <p className="text-sm text-[var(--pui-text-muted)]">
          Upload screenshots or describe interfaces to extract inspectable, editable Design DNA.
        </p>
      </div>

      {error && <div className="p-3 border border-red-800 bg-red-950/30 rounded text-xs text-red-300">{error}</div>}

      <div className="grid md:grid-cols-2 gap-4">
        <form onSubmit={handleAddDescription} className="p-4 border border-[var(--pui-border)] bg-[var(--pui-surface)] rounded space-y-3">
          <div className="text-xs font-mono uppercase text-[var(--pui-accent)]">Add Reference Description</div>
          <input
            type="text"
            required
            placeholder="Reference title (e.g. Linear Issue View)"
            value={title}
            onChange={(e) => setTitle(e.target.value)}
            className="w-full px-3 py-1.5 text-sm bg-[var(--pui-bg)] border border-[var(--pui-border)] rounded"
          />
          <select
            value={category}
            onChange={(e) => setCategory(e.target.value)}
            className="w-full px-3 py-1.5 text-sm bg-[var(--pui-bg)] border border-[var(--pui-border)] rounded"
          >
            <option value="developer_tool">Developer Tool</option>
            <option value="ai_research">AI Research</option>
            <option value="portfolio">Portfolio</option>
            <option value="analytics">Analytics</option>
            <option value="saas">SaaS</option>
          </select>
          <textarea
            required
            minLength={10}
            rows={2}
            placeholder="Describe layout, density, typography, navigation (e.g. dark compact sidebar with crisp sans typography)..."
            value={description}
            onChange={(e) => setDescription(e.target.value)}
            className="w-full px-3 py-1.5 text-sm bg-[var(--pui-bg)] border border-[var(--pui-border)] rounded"
          />
          <button
            type="submit"
            disabled={loading}
            className="px-3 py-1.5 text-xs font-medium bg-[var(--pui-accent)] text-[var(--pui-accent-fg)] rounded"
          >
            Extract Design DNA
          </button>
        </form>

        <form onSubmit={handleUploadScreenshot} className="p-4 border border-[var(--pui-border)] bg-[var(--pui-surface)] rounded space-y-3">
          <div className="text-xs font-mono uppercase text-[var(--pui-accent)]">Upload Screenshot (PNG/JPG/WEBP)</div>
          <input
            type="file"
            accept=".png,.jpg,.jpeg,.webp"
            onChange={(e) => setFile(e.target.files?.[0] || null)}
            className="w-full text-xs text-[var(--pui-text-muted)]"
          />
          <p className="text-xs text-[var(--pui-text-muted)]">
            Extracts dominant palette, luminance polarity, and density. Unobservable motion/UX traits are marked unknown.
          </p>
          <button
            type="submit"
            disabled={loading || !file}
            className="px-3 py-1.5 text-xs font-medium border border-[var(--pui-accent)] text-[var(--pui-accent)] rounded disabled:opacity-40"
          >
            Upload & Analyze Pixels
          </button>
        </form>
      </div>

      <div className="grid md:grid-cols-3 gap-4">
        <div className="border border-[var(--pui-border)] bg-[var(--pui-surface)] rounded p-3 space-y-2">
          <div className="text-xs font-mono text-[var(--pui-text-muted)]">REFERENCES ({refs.length})</div>
          {refs.length === 0 ? (
            <div className="text-xs text-[var(--pui-text-muted)] py-4">No references yet. Add one above.</div>
          ) : (
            refs.map((r) => (
              <button
                key={r.id}
                type="button"
                onClick={() => setSelected(r)}
                className={`w-full text-left p-2.5 rounded border text-xs ${
                  selected?.id === r.id
                    ? "border-[var(--pui-accent)] bg-[var(--pui-surface-elevated)]"
                    : "border-[var(--pui-border)] bg-[var(--pui-bg)]"
                }`}
              >
                <div className="font-medium">{r.title}</div>
                <div className="text-[var(--pui-text-muted)] font-mono mt-0.5">
                  {r.source_type} · {r.category} · {r.processing_status}
                </div>
              </button>
            ))
          )}
        </div>

        <div className="md:col-span-2 border border-[var(--pui-border)] bg-[var(--pui-surface)] rounded p-4">
          {selected?.dna ? (
            <div className="space-y-3">
              <div className="flex items-center justify-between">
                <div>
                  <div className="text-sm font-semibold">{selected.title} — Design DNA</div>
                  <div className="text-xs font-mono text-[var(--pui-text-muted)]">
                    Confidence: {selected.dna.overall_confidence}
                  </div>
                </div>
                <div className="flex gap-2">
                  <button
                    type="button"
                    onClick={() => handleUpdateTheme("dark")}
                    className="px-2 py-1 text-xs border border-[var(--pui-border)] rounded hover:border-[var(--pui-accent)]"
                  >
                    Set Dark
                  </button>
                  <button
                    type="button"
                    onClick={() => handleUpdateTheme("light")}
                    className="px-2 py-1 text-xs border border-[var(--pui-border)] rounded hover:border-[var(--pui-accent)]"
                  >
                    Set Light
                  </button>
                </div>
              </div>
              <pre className="text-xs font-mono p-3 bg-[var(--pui-bg)] border border-[var(--pui-border)] rounded overflow-auto max-h-80">
                {JSON.stringify(selected.dna, null, 2)}
              </pre>
            </div>
          ) : (
            <div className="text-xs text-[var(--pui-text-muted)] py-8 text-center">
              Select a reference to inspect its extracted Design DNA.
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
