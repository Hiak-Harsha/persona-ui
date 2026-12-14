"use client";

import { useEffect, useState } from "react";
import { apiRequest } from "@/lib/api";

interface ProjectItem {
  id: string;
  name: string;
  slug: string;
  category: string;
  tech_stack: string;
  context_brief: {
    layout_strategy?: string;
    rationale?: string;
    effective_decisions?: Record<string, unknown>;
    context_adaptations?: string[];
    recommended_preferences?: Array<{
      dimension: string;
      preference_key: string;
      recommended_value: string;
      calculated_score: number;
      matched_signals: string[];
      matches_user_profile: boolean;
      reason: string;
    }>;
  };
}

interface GeneratedSpec {
  specification_id: string;
  version: number;
  framework: string;
  tokens: {
    colors: Record<string, string>;
    radius: Record<string, string>;
    spacing: Record<string, number>;
  };
  ux_spec: Record<string, unknown>;
  contract: Record<string, unknown>;
  css_variables: string;
  tailwind_config: string;
  framework_artifacts?: {
    react?: string;
    vue?: string;
    svelte?: string;
    figma_variables?: Record<string, unknown>;
  };
}

export function ProjectsSection() {
  const [projects, setProjects] = useState<ProjectItem[]>([]);
  const [selected, setSelected] = useState<ProjectItem | null>(null);
  const [spec, setSpec] = useState<GeneratedSpec | null>(null);
  const [artifactTab, setArtifactTab] = useState<"specimen" | "ux" | "css" | "frameworks" | "contract">("specimen");
  const [overrideNotice, setOverrideNotice] = useState<string | null>(null);
  const [name, setName] = useState("");
  const [category, setCategory] = useState("developer_tool");
  const [description, setDescription] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function loadProjects() {
    try {
      const data = await apiRequest<ProjectItem[]>("/projects");
      setProjects(data);
      if (data.length > 0 && !selected) setSelected(data[0]);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to load projects");
    }
  }

  useEffect(() => {
    loadProjects();
  }, []);

  async function handleCreate(e: React.FormEvent) {
    e.preventDefault();
    setLoading(true);
    setError(null);
    try {
      const created = await apiRequest<ProjectItem>("/projects", {
        method: "POST",
        body: JSON.stringify({ name, category, description, tech_stack: "nextjs" }),
      });
      setName("");
      setDescription("");
      await loadProjects();
      setSelected(created);
      setSpec(null);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to create project");
    } finally {
      setLoading(false);
    }
  }

  async function handleGenerate(projectId: string) {
    setLoading(true);
    setError(null);
    try {
      const generated = await apiRequest<GeneratedSpec>("/designs/generate", {
        method: "POST",
        body: JSON.stringify({ project_id: projectId, framework: "nextjs" }),
      });
      setSpec(generated);
      setArtifactTab("specimen");
      setOverrideNotice(null);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to generate design contract");
    } finally {
      setLoading(false);
    }
  }

  async function applyProjectOverride(key: string, value: string) {
    if (!selected) return;
    setError(null);
    try {
      await apiRequest(`/projects/${selected.id}/overrides`, {
        method: "PUT",
        body: JSON.stringify({ project_overrides: { [key]: value } }),
      });
      setOverrideNotice(`Applied project override '${key} = ${value}' (Global Profile untouched).`);
      await handleGenerate(selected.id);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to apply project override");
    }
  }

  return (
    <div className="space-y-6">
      <header className="border-b border-[var(--pui-border)] pb-4">
        <div className="text-[10px] font-mono uppercase tracking-[0.18em] text-[var(--pui-accent)]">
          04 · PROJECT CONTEXT &amp; SYNTHESIS
        </div>
        <h1 className="font-display text-4xl mt-1">Projects &amp; Design Contracts</h1>
      </header>

      {error && <div className="p-3 border border-red-200 bg-red-50 text-xs text-[var(--pui-danger)]">{error}</div>}

      <form
        onSubmit={handleCreate}
        className="p-5 border border-[var(--pui-border)] bg-[var(--pui-surface)] grid md:grid-cols-4 gap-3 items-end"
      >
        <div>
          <label className="block text-[10px] font-mono uppercase text-[var(--pui-text-muted)] mb-1">
            Project Name
          </label>
          <input
            type="text"
            required
            placeholder="Observability Console"
            value={name}
            onChange={(e) => setName(e.target.value)}
            className="w-full px-3 py-1.5 text-xs bg-[var(--pui-bg)] border border-[var(--pui-border)] rounded-[2px]"
          />
        </div>
        <div>
          <label className="block text-[10px] font-mono uppercase text-[var(--pui-text-muted)] mb-1">
            Category
          </label>
          <select
            value={category}
            onChange={(e) => setCategory(e.target.value)}
            className="w-full px-3 py-1.5 text-xs bg-[var(--pui-bg)] border border-[var(--pui-border)] rounded-[2px]"
          >
            <option value="developer_tool">Developer Tool</option>
            <option value="ai_research">AI Research</option>
            <option value="portfolio">Portfolio</option>
            <option value="analytics">Analytics</option>
            <option value="saas">SaaS</option>
          </select>
        </div>
        <div>
          <label className="block text-[10px] font-mono uppercase text-[var(--pui-text-muted)] mb-1">
            Requirements
          </label>
          <input
            type="text"
            placeholder="Dense logs, keyboard nav"
            value={description}
            onChange={(e) => setDescription(e.target.value)}
            className="w-full px-3 py-1.5 text-xs bg-[var(--pui-bg)] border border-[var(--pui-border)] rounded-[2px]"
          />
        </div>
        <button
          type="submit"
          disabled={loading}
          className="px-4 py-2 text-[11px] font-mono uppercase tracking-wider bg-[var(--pui-text)] text-[var(--pui-surface)] rounded-[2px] hover:bg-[var(--pui-accent)]"
        >
          Create Project →
        </button>
      </form>

      <div className="grid md:grid-cols-12 border border-[var(--pui-border)] bg-[var(--pui-surface)] divide-y md:divide-y-0 md:divide-x divide-[var(--pui-border)]">
        <div className="md:col-span-4 divide-y divide-[var(--pui-border)]">
          <div className="px-4 py-2.5 text-[10px] font-mono uppercase tracking-wider text-[var(--pui-text-muted)] bg-[var(--pui-bg)]">
            Projects ({projects.length})
          </div>
          {projects.length === 0 ? (
            <div className="p-6 text-xs text-[var(--pui-text-muted)]">No projects yet.</div>
          ) : (
            projects.map((p) => (
              <button
                key={p.id}
                type="button"
                onClick={() => {
                  setSelected(p);
                  setSpec(null);
                }}
                className={`w-full text-left px-4 py-3 text-xs transition-colors ${
                  selected?.id === p.id
                    ? "bg-[var(--pui-bg)] border-l-2 border-l-[var(--pui-accent)]"
                    : "hover:bg-[var(--pui-bg)]/50"
                }`}
              >
                <div className="font-medium">{p.name}</div>
                <div className="font-mono text-[11px] text-[var(--pui-text-muted)] mt-0.5">{p.category}</div>
              </button>
            ))
          )}
        </div>

        <div className="md:col-span-8 p-6 space-y-6">
          {selected ? (
            <>
              <div className="flex flex-wrap items-center justify-between gap-3 border-b border-[var(--pui-border)] pb-4">
                <div>
                  <h2 className="font-display text-2xl">{selected.name}</h2>
                  <div className="text-[11px] font-mono text-[var(--pui-text-muted)]">
                    ID: {selected.id} · {selected.category}
                  </div>
                </div>
                <div className="flex flex-wrap gap-2">
                  <button
                    type="button"
                    onClick={() => applyProjectOverride("theme_mode", "light")}
                    className="px-2.5 py-1.5 text-[11px] font-mono border border-[var(--pui-border)] hover:border-[var(--pui-text)]"
                  >
                    Override Light
                  </button>
                  <button
                    type="button"
                    onClick={() => applyProjectOverride("theme_mode", "dark")}
                    className="px-2.5 py-1.5 text-[11px] font-mono border border-[var(--pui-border)] hover:border-[var(--pui-text)]"
                  >
                    Override Dark
                  </button>
                  <button
                    type="button"
                    disabled={loading}
                    onClick={() => handleGenerate(selected.id)}
                    className="px-4 py-2 text-[11px] font-mono uppercase tracking-wider bg-[var(--pui-accent)] text-white rounded-[2px] hover:opacity-90"
                  >
                    Generate Contract →
                  </button>
                </div>
              </div>

              {overrideNotice && (
                <div aria-live="polite" className="p-2.5 border border-emerald-300 bg-emerald-50 text-xs font-mono">
                  {overrideNotice}
                </div>
              )}

              {/* Context Brief */}
              <div className="p-4 border border-[var(--pui-border)] bg-[var(--pui-bg)] space-y-2">
                <div className="text-[10px] font-mono uppercase text-[var(--pui-text-muted)]">
                  Project Context Brief · {selected.context_brief?.layout_strategy}
                </div>
                <p className="text-xs leading-relaxed">{selected.context_brief?.rationale}</p>
                {selected.context_brief?.effective_decisions && (
                  <div className="flex flex-wrap gap-2 pt-1">
                    {Object.entries(selected.context_brief.effective_decisions).map(([k, v]) => (
                      <span
                        key={k}
                        className="px-2 py-0.5 text-[10px] font-mono border border-[var(--pui-border)] bg-[var(--pui-surface)]"
                      >
                        {k}: {String(v)}
                      </span>
                    ))}
                  </div>
                )}
              </div>

              {selected.context_brief?.recommended_preferences &&
                selected.context_brief.recommended_preferences.length > 0 && (
                  <div className="border border-[var(--pui-border)] bg-[var(--pui-bg)]">
                    <div className="px-4 py-2.5 border-b border-[var(--pui-border)] text-[10px] font-mono uppercase text-[var(--pui-accent)]">
                      Calculated UI &amp; UX Recommendations (Domain + Category + Your Profile)
                    </div>
                    <div className="divide-y divide-[var(--pui-border)]">
                      {selected.context_brief.recommended_preferences.map((rec) => (
                        <div
                          key={rec.preference_key}
                          className="p-3.5 flex flex-col sm:flex-row sm:items-center justify-between gap-3"
                        >
                          <div>
                            <div className="text-xs font-mono">
                              <span className="text-[var(--pui-text-muted)]">[{rec.dimension}]</span>{" "}
                              <span className="font-semibold">{rec.preference_key}</span> →{" "}
                              <span className="text-[var(--pui-accent)]">{rec.recommended_value}</span>
                              <span className="ml-2 text-[10px] text-[var(--pui-text-muted)]">
                                Score {Math.round(rec.calculated_score * 100)}%
                              </span>
                            </div>
                            <div className="text-xs text-[var(--pui-text-muted)] mt-0.5">{rec.reason}</div>
                          </div>
                          <button
                            type="button"
                            onClick={() => applyProjectOverride(rec.preference_key, rec.recommended_value)}
                            className="px-2.5 py-1 text-[10px] font-mono uppercase border border-[var(--pui-border)] bg-[var(--pui-surface)] hover:border-[var(--pui-text)] shrink-0"
                          >
                            Apply Override
                          </button>
                        </div>
                      ))}
                    </div>
                  </div>
                )}

              {spec && (
                <div className="space-y-4">
                  <div className="flex flex-wrap border-b border-[var(--pui-border)] gap-4">
                    {(["specimen", "ux", "css", "frameworks", "contract"] as const).map((tab) => (
                      <button
                        key={tab}
                        type="button"
                        onClick={() => setArtifactTab(tab)}
                        className={`pb-2 text-[11px] font-mono uppercase border-b-2 ${
                          artifactTab === tab
                            ? "border-[var(--pui-accent)] text-[var(--pui-text)]"
                            : "border-transparent text-[var(--pui-text-muted)]"
                        }`}
                      >
                        {tab === "specimen"
                          ? "Live Specimen"
                          : tab === "ux"
                          ? "UX & A11y Spec"
                          : tab === "css"
                          ? "CSS Variables"
                          : tab === "frameworks"
                          ? "Vue / Svelte / Figma"
                          : "Contract JSON"}
                      </button>
                    ))}
                  </div>

                  {artifactTab === "specimen" && (
                    <div
                      className="p-6 border space-y-4"
                      style={{
                        backgroundColor: spec.tokens.colors.bg,
                        borderColor: spec.tokens.colors.border,
                        color: spec.tokens.colors.text_primary,
                        borderRadius: spec.tokens.radius.md,
                      }}
                    >
                      <div className="flex items-center justify-between">
                        <span className="text-xs font-mono" style={{ color: spec.tokens.colors.text_secondary }}>
                          RENDERED SPECIMEN · v{spec.version}
                        </span>
                        <span
                          className="px-2.5 py-1 text-xs font-medium"
                          style={{
                            backgroundColor: spec.tokens.colors.accent,
                            color: spec.tokens.colors.accent_fg,
                            borderRadius: spec.tokens.radius.sm,
                          }}
                        >
                          Primary Action
                        </span>
                      </div>
                      <div
                        className="p-4 border"
                        style={{
                          backgroundColor: spec.tokens.colors.surface,
                          borderColor: spec.tokens.colors.border,
                          borderRadius: spec.tokens.radius.md,
                        }}
                      >
                        <div className="text-sm font-medium">{selected.name} Workspace Surface</div>
                        <p className="text-xs mt-1" style={{ color: spec.tokens.colors.text_secondary }}>
                          Rendered directly from generated Personal Design Contract tokens.
                        </p>
                      </div>
                    </div>
                  )}

                  {artifactTab === "ux" && (
                    <pre className="text-xs font-mono p-4 bg-[var(--pui-bg)] border border-[var(--pui-border)] overflow-auto max-h-72">
                      {JSON.stringify(spec.ux_spec, null, 2)}
                    </pre>
                  )}

                  {artifactTab === "css" && (
                    <pre className="text-xs font-mono p-4 bg-[var(--pui-bg)] border border-[var(--pui-border)] overflow-auto max-h-72">
                      {spec.css_variables}
                    </pre>
                  )}

                  {artifactTab === "frameworks" && (
                    <div className="space-y-3">
                      <div className="text-[10px] font-mono uppercase text-[var(--pui-text-muted)]">Vue 3 SFC</div>
                      <pre className="text-xs font-mono p-3 bg-[var(--pui-bg)] border border-[var(--pui-border)] overflow-auto max-h-40">
                        {spec.framework_artifacts?.vue || ""}
                      </pre>
                      <div className="text-[10px] font-mono uppercase text-[var(--pui-text-muted)]">Svelte 5</div>
                      <pre className="text-xs font-mono p-3 bg-[var(--pui-bg)] border border-[var(--pui-border)] overflow-auto max-h-40">
                        {spec.framework_artifacts?.svelte || ""}
                      </pre>
                      <div className="text-[10px] font-mono uppercase text-[var(--pui-text-muted)]">Figma Variables JSON</div>
                      <pre className="text-xs font-mono p-3 bg-[var(--pui-bg)] border border-[var(--pui-border)] overflow-auto max-h-40">
                        {JSON.stringify(spec.framework_artifacts?.figma_variables || {}, null, 2)}
                      </pre>
                    </div>
                  )}

                  {artifactTab === "contract" && (
                    <pre className="text-xs font-mono p-4 bg-[var(--pui-bg)] border border-[var(--pui-border)] overflow-auto max-h-64">
                      {JSON.stringify(spec.contract, null, 2)}
                    </pre>
                  )}
                </div>
              )}
            </>
          ) : (
            <div className="text-xs text-[var(--pui-text-muted)] py-12 text-center">
              Select a project to inspect its Context Brief and generate a Personal Design Contract.
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
