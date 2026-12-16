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
    color_system: {
      theme_mode?: string;
      background?: string;
      surface?: string;
      text_primary?: string;
      accent?: string;
      palette?: Array<{ hex: string; coverage: number }>;
    };
    typography_system: {
      style?: string;
      heading_font?: string;
      body_font?: string;
      scale_ratio?: number;
    };
    layout_system: {
      density?: string;
      navigation_pattern?: string;
      max_content_width?: string;
    };
    motion_system: { intensity?: string };
    observable_confidence: Record<string, number>;
  } | null;
}

export function ReferencesSection() {
  const [refs, setRefs] = useState<ReferenceItem[]>([]);
  const [selected, setSelected] = useState<ReferenceItem | null>(null);
  const [searchQuery, setSearchQuery] = useState("");
  const [filterCategory, setFilterCategory] = useState("");
  const [showRawJson, setShowRawJson] = useState(false);
  const [title, setTitle] = useState("");
  const [category, setCategory] = useState("developer_tool");
  const [description, setDescription] = useState("");
  const [sourceUrl, setSourceUrl] = useState("");
  const [file, setFile] = useState<File | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function loadRefs(q = searchQuery, cat = filterCategory) {
    try {
      const params = new URLSearchParams();
      if (q) {
        params.set("q", q);
        params.set("semantic", "true");
      }
      if (cat) params.set("category", cat);
      const qs = params.toString() ? `?${params.toString()}` : "";
      const data = await apiRequest<ReferenceItem[]>(`/references${qs}`);
      setRefs(data);
      if (data.length > 0) {
        setSelected((prev) => (prev ? data.find((d) => d.id === prev.id) || data[0] : data[0]));
      } else {
        setSelected(null);
      }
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

  async function handleAddUrl(e: React.FormEvent) {
    e.preventDefault();
    if (!sourceUrl.trim()) return;
    setLoading(true);
    setError(null);
    try {
      const created = await apiRequest<ReferenceItem>("/references/url", {
        method: "POST",
        body: JSON.stringify({
          title: title || sourceUrl,
          source_url: sourceUrl,
          category,
        }),
      });
      setTitle("");
      setSourceUrl("");
      await loadRefs();
      setSelected(created);
    } catch (err) {
      setError(err instanceof Error ? err.message : "URL inspection failed");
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

  async function handleSeedStarters() {
    setLoading(true);
    setError(null);
    try {
      await apiRequest("/references/seed-starters", { method: "POST" });
      await loadRefs();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to load curated starters");
    } finally {
      setLoading(false);
    }
  }

  const dna = selected?.dna;

  return (
    <div className="space-y-6">
      <header className="flex flex-col sm:flex-row sm:items-end justify-between border-b border-[var(--pui-border)] pb-4 gap-3">
        <div>
          <div className="text-[10px] font-mono uppercase tracking-[0.18em] text-[var(--pui-accent)]">
            02 · REFERENCE INTELLIGENCE
          </div>
          <h1 className="font-display text-4xl mt-1">Reference Library &amp; Design DNA</h1>
        </div>
        <button
          type="button"
          disabled={loading}
          onClick={handleSeedStarters}
          className="px-3 py-1.5 text-[11px] font-mono uppercase tracking-wider border border-[var(--pui-border)] bg-[var(--pui-surface)] hover:border-[var(--pui-text)]"
        >
          + Load Curated Starters
        </button>
      </header>

      {error && <div className="p-3 border border-red-200 bg-red-50 text-xs text-[var(--pui-danger)]">{error}</div>}

      <div className="grid md:grid-cols-2 border border-[var(--pui-border)] bg-[var(--pui-surface)] divide-y md:divide-y-0 md:divide-x divide-[var(--pui-border)]">
        <form onSubmit={handleAddDescription} className="p-5 space-y-3">
          <div className="text-[11px] font-mono uppercase text-[var(--pui-accent)]">Describe Reference</div>
          <div className="grid grid-cols-2 gap-2">
            <input
              type="text"
              required
              placeholder="Title (e.g. Linear Issue View)"
              value={title}
              onChange={(e) => setTitle(e.target.value)}
              className="px-3 py-1.5 text-xs bg-[var(--pui-bg)] border border-[var(--pui-border)] rounded-[2px]"
            />
            <select
              value={category}
              onChange={(e) => setCategory(e.target.value)}
              className="px-3 py-1.5 text-xs bg-[var(--pui-bg)] border border-[var(--pui-border)] rounded-[2px]"
            >
              <option value="developer_tool">Developer Tool</option>
              <option value="ai_research">AI Research</option>
              <option value="portfolio">Portfolio</option>
              <option value="analytics">Analytics</option>
              <option value="saas">SaaS</option>
            </select>
          </div>
          <textarea
            required
            minLength={10}
            rows={2}
            placeholder="Describe polarity, density, typography, navigation..."
            value={description}
            onChange={(e) => setDescription(e.target.value)}
            className="w-full px-3 py-1.5 text-xs bg-[var(--pui-bg)] border border-[var(--pui-border)] rounded-[2px]"
          />
          <button
            type="submit"
            disabled={loading}
            className="px-4 py-1.5 text-[11px] font-mono uppercase tracking-wider bg-[var(--pui-text)] text-[var(--pui-surface)] rounded-[2px] hover:bg-[var(--pui-accent)]"
          >
            Extract DNA →
          </button>
        </form>

        <form onSubmit={handleUploadScreenshot} className="p-5 space-y-3 flex flex-col justify-between">
          <div className="space-y-2">
            <div className="text-[11px] font-mono uppercase text-[var(--pui-accent)]">Analyze Screenshot</div>
            <input
              type="file"
              accept=".png,.jpg,.jpeg,.webp"
              onChange={(e) => setFile(e.target.files?.[0] || null)}
              className="w-full text-xs text-[var(--pui-text-muted)]"
            />
            <p className="text-xs text-[var(--pui-text-muted)]">
              Quantizes palette, measures luminance polarity, and marks unobservable motion/interactions as{" "}
              <code className="text-[11px]">unknown</code>.
            </p>
          </div>
          <div>
            <button
              type="submit"
              disabled={loading || !file}
              className="px-4 py-1.5 text-[11px] font-mono uppercase tracking-wider border border-[var(--pui-text)] text-[var(--pui-text)] rounded-[2px] hover:bg-[var(--pui-text)] hover:text-[var(--pui-surface)] disabled:opacity-40"
            >
              Upload &amp; Analyze Pixels
            </button>
          </div>
        </form>
      </div>

      <form onSubmit={handleAddUrl} className="p-4 border border-[var(--pui-border)] bg-[var(--pui-surface)] flex flex-col sm:flex-row gap-2 items-stretch sm:items-center">
        <span className="text-[11px] font-mono uppercase text-[var(--pui-accent)] shrink-0">Inspect Public URL</span>
        <input
          type="url"
          required
          placeholder="https://linear.app or https://stripe.com"
          value={sourceUrl}
          onChange={(e) => setSourceUrl(e.target.value)}
          aria-label="Public website URL"
          className="flex-1 px-3 py-1.5 text-xs bg-[var(--pui-bg)] border border-[var(--pui-border)] rounded-[2px]"
        />
        <button
          type="submit"
          disabled={loading || !sourceUrl}
          className="px-4 py-1.5 text-[11px] font-mono uppercase tracking-wider bg-[var(--pui-text)] text-[var(--pui-surface)] rounded-[2px] hover:bg-[var(--pui-accent)] disabled:opacity-40 shrink-0"
        >
          Ingest URL DNA →
        </button>
      </form>

      <div className="grid md:grid-cols-12 border border-[var(--pui-border)] bg-[var(--pui-surface)] divide-y md:divide-y-0 md:divide-x divide-[var(--pui-border)]">
        <div className="md:col-span-4 divide-y divide-[var(--pui-border)]">
          <div className="p-3 bg-[var(--pui-bg)] space-y-2">
            <div className="text-[10px] font-mono uppercase tracking-wider text-[var(--pui-text-muted)]">
              Catalog ({refs.length})
            </div>
            <div className="flex gap-1.5">
              <input
                type="search"
                value={searchQuery}
                onChange={(e) => {
                  setSearchQuery(e.target.value);
                  loadRefs(e.target.value, filterCategory);
                }}
                placeholder="Search title, tags..."
                aria-label="Search references"
                className="flex-1 px-2 py-1 text-xs bg-[var(--pui-surface)] border border-[var(--pui-border)] rounded-[2px]"
              />
              <select
                value={filterCategory}
                onChange={(e) => {
                  setFilterCategory(e.target.value);
                  loadRefs(searchQuery, e.target.value);
                }}
                aria-label="Filter by category"
                className="px-2 py-1 text-xs bg-[var(--pui-surface)] border border-[var(--pui-border)] rounded-[2px]"
              >
                <option value="">All</option>
                <option value="developer_tool">Dev</option>
                <option value="ai_research">AI</option>
                <option value="portfolio">Portfolio</option>
                <option value="analytics">Analytics</option>
                <option value="saas">SaaS</option>
              </select>
            </div>
          </div>
          {refs.length === 0 ? (
            <div className="p-6 text-xs text-[var(--pui-text-muted)]">No references yet. Add one above.</div>
          ) : (
            refs.map((r) => (
              <button
                key={r.id}
                type="button"
                onClick={() => setSelected(r)}
                className={`w-full text-left px-4 py-3 text-xs transition-colors ${
                  selected?.id === r.id
                    ? "bg-[var(--pui-bg)] border-l-2 border-l-[var(--pui-accent)]"
                    : "hover:bg-[var(--pui-bg)]/50"
                }`}
              >
                <div className="font-medium">{r.title}</div>
                <div className="text-[11px] font-mono text-[var(--pui-text-muted)] mt-0.5">
                  {r.source_type} · {r.category}
                </div>
              </button>
            ))
          )}
        </div>

        <div className="md:col-span-8 p-6">
          {selected && dna ? (
            <div className="space-y-6">
              <div className="flex flex-wrap items-center justify-between gap-3 border-b border-[var(--pui-border)] pb-4">
                <div>
                  <h2 className="font-display text-2xl">{selected.title}</h2>
                  <div className="text-[11px] font-mono text-[var(--pui-text-muted)]">
                    Overall Confidence: {Math.round(dna.overall_confidence * 100)}% · Motion:{" "}
                    {dna.motion_system?.intensity || "unknown"}
                  </div>
                </div>
                <div className="flex items-center gap-2">
                  <button
                    type="button"
                    onClick={() => handleUpdateTheme("dark")}
                    className="px-2.5 py-1 text-[11px] font-mono border border-[var(--pui-border)] hover:border-[var(--pui-text)]"
                  >
                    Mark Dark
                  </button>
                  <button
                    type="button"
                    onClick={() => handleUpdateTheme("light")}
                    className="px-2.5 py-1 text-[11px] font-mono border border-[var(--pui-border)] hover:border-[var(--pui-text)]"
                  >
                    Mark Light
                  </button>
                  <button
                    type="button"
                    onClick={() => setShowRawJson((v) => !v)}
                    className="px-2.5 py-1 text-[11px] font-mono border border-[var(--pui-border)] text-[var(--pui-accent)]"
                  >
                    {showRawJson ? "Visual View" : "Raw JSON"}
                  </button>
                </div>
              </div>

              {showRawJson ? (
                <pre className="text-xs font-mono p-4 bg-[var(--pui-bg)] border border-[var(--pui-border)] overflow-auto max-h-96">
                  {JSON.stringify(dna, null, 2)}
                </pre>
              ) : (
                <div className="space-y-6">
                  {/* Live Color Swatch Strip */}
                  <div>
                    <div className="text-[10px] font-mono uppercase text-[var(--pui-text-muted)] mb-2">
                      Extracted Color System ({dna.color_system?.theme_mode})
                    </div>
                    <div className="grid grid-cols-4 border border-[var(--pui-border)] divide-x divide-[var(--pui-border)]">
                      {[
                        { label: "Background", hex: dna.color_system?.background || "#111" },
                        { label: "Surface", hex: dna.color_system?.surface || "#222" },
                        { label: "Text", hex: dna.color_system?.text_primary || "#eee" },
                        { label: "Accent", hex: dna.color_system?.accent || "#38bdf8" },
                      ].map((swatch) => (
                        <div key={swatch.label} className="p-3 bg-[var(--pui-bg)]">
                          <div
                            className="h-8 w-full border border-[var(--pui-border)]"
                            style={{ backgroundColor: swatch.hex }}
                          />
                          <div className="text-[11px] font-medium mt-2">{swatch.label}</div>
                          <div className="text-[10px] font-mono text-[var(--pui-text-muted)]">{swatch.hex}</div>
                        </div>
                      ))}
                    </div>
                  </div>

                  {/* Typography & Layout Specimen */}
                  <div className="grid sm:grid-cols-2 gap-4">
                    <div className="p-4 border border-[var(--pui-border)] bg-[var(--pui-bg)]">
                      <div className="text-[10px] font-mono uppercase text-[var(--pui-text-muted)]">Typography</div>
                      <div className="text-lg font-medium mt-1">{dna.typography_system?.style}</div>
                      <div className="text-[11px] font-mono text-[var(--pui-text-muted)] mt-1">
                        Scale {dna.typography_system?.scale_ratio} · {dna.typography_system?.heading_font}
                      </div>
                    </div>
                    <div className="p-4 border border-[var(--pui-border)] bg-[var(--pui-bg)]">
                      <div className="text-[10px] font-mono uppercase text-[var(--pui-text-muted)]">Layout &amp; Nav</div>
                      <div className="text-lg font-medium mt-1">
                        {dna.layout_system?.density} · {dna.layout_system?.navigation_pattern}
                      </div>
                      <div className="text-[11px] font-mono text-[var(--pui-text-muted)] mt-1">
                        Max width {dna.layout_system?.max_content_width}
                      </div>
                    </div>
                  </div>

                  {/* Observability Confidence Bars */}
                  <div>
                    <div className="text-[10px] font-mono uppercase text-[var(--pui-text-muted)] mb-2">
                      Observability Confidence Breakdown
                    </div>
                    <div className="space-y-2">
                      {Object.entries(dna.observable_confidence || {}).map(([key, score]) => (
                        <div key={key} className="flex items-center gap-3 text-xs">
                          <span className="w-36 font-mono text-[11px] text-[var(--pui-text-muted)]">{key}</span>
                          <div className="flex-1 h-2 bg-[var(--pui-surface-muted)]">
                            <div
                              className="h-full bg-[var(--pui-accent)]"
                              style={{ width: `${Math.round(Number(score) * 100)}%` }}
                            />
                          </div>
                          <span className="w-10 text-right font-mono text-[11px]">
                            {Math.round(Number(score) * 100)}%
                          </span>
                        </div>
                      ))}
                    </div>
                  </div>
                </div>
              )}
            </div>
          ) : (
            <div className="text-xs text-[var(--pui-text-muted)] py-12 text-center">
              Select a reference from the catalog to inspect its Design DNA.
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
