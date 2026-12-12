"use client";

import { useEffect, useState } from "react";
import { apiRequest } from "@/lib/api";

interface ProjectItem {
  id: string;
  name: string;
  slug: string;
  category: string;
  tech_stack: string;
  context_brief: Record<string, unknown>;
}

interface GeneratedSpec {
  specification_id: string;
  version: number;
  framework: string;
  contract: Record<string, unknown>;
  css_variables: string;
  tailwind_config: string;
}

export function ProjectsSection() {
  const [projects, setProjects] = useState<ProjectItem[]>([]);
  const [selected, setSelected] = useState<ProjectItem | null>(null);
  const [spec, setSpec] = useState<GeneratedSpec | null>(null);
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
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to generate design contract");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="space-y-6">
      <div className="border-b border-[var(--pui-border)] pb-3">
        <h2 className="text-lg font-semibold">Project Workspace & Personal Design Contracts</h2>
        <p className="text-sm text-[var(--pui-text-muted)]">
          Each project receives a context-aware brief and generates a portable Personal Design Contract.
        </p>
      </div>

      {error && <div className="p-3 border border-red-800 bg-red-950/30 rounded text-xs text-red-300">{error}</div>}

      <form onSubmit={handleCreate} className="p-4 border border-[var(--pui-border)] bg-[var(--pui-surface)] rounded grid md:grid-cols-4 gap-3 items-end">
        <div>
          <label className="block text-xs text-[var(--pui-text-muted)] mb-1">Project Name</label>
          <input
            type="text"
            required
            placeholder="Observability Console"
            value={name}
            onChange={(e) => setName(e.target.value)}
            className="w-full px-3 py-1.5 text-sm bg-[var(--pui-bg)] border border-[var(--pui-border)] rounded"
          />
        </div>
        <div>
          <label className="block text-xs text-[var(--pui-text-muted)] mb-1">Category</label>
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
        </div>
        <div>
          <label className="block text-xs text-[var(--pui-text-muted)] mb-1">Requirements Summary</label>
          <input
            type="text"
            placeholder="Dense logs, keyboard nav, dark workspace"
            value={description}
            onChange={(e) => setDescription(e.target.value)}
            className="w-full px-3 py-1.5 text-sm bg-[var(--pui-bg)] border border-[var(--pui-border)] rounded"
          />
        </div>
        <button
          type="submit"
          disabled={loading}
          className="px-4 py-2 text-xs font-medium bg-[var(--pui-accent)] text-[var(--pui-accent-fg)] rounded"
        >
          Create Project
        </button>
      </form>

      <div className="grid md:grid-cols-3 gap-4">
        <div className="border border-[var(--pui-border)] bg-[var(--pui-surface)] rounded p-3 space-y-2">
          <div className="text-xs font-mono text-[var(--pui-text-muted)]">PROJECTS ({projects.length})</div>
          {projects.length === 0 ? (
            <div className="text-xs text-[var(--pui-text-muted)] py-4">No projects yet.</div>
          ) : (
            projects.map((p) => (
              <button
                key={p.id}
                type="button"
                onClick={() => {
                  setSelected(p);
                  setSpec(null);
                }}
                className={`w-full text-left p-2.5 rounded border text-xs ${
                  selected?.id === p.id
                    ? "border-[var(--pui-accent)] bg-[var(--pui-surface-elevated)]"
                    : "border-[var(--pui-border)] bg-[var(--pui-bg)]"
                }`}
              >
                <div className="font-medium">{p.name}</div>
                <div className="font-mono text-[var(--pui-text-muted)] mt-0.5">{p.category}</div>
              </button>
            ))
          )}
        </div>

        <div className="md:col-span-2 border border-[var(--pui-border)] bg-[var(--pui-surface)] rounded p-4 space-y-4">
          {selected ? (
            <>
              <div className="flex items-center justify-between">
                <div>
                  <h3 className="text-sm font-semibold">{selected.name}</h3>
                  <div className="text-xs font-mono text-[var(--pui-text-muted)]">
                    ID: {selected.id} · Category: {selected.category}
                  </div>
                </div>
                <button
                  type="button"
                  disabled={loading}
                  onClick={() => handleGenerate(selected.id)}
                  className="px-3 py-1.5 text-xs font-medium bg-[var(--pui-accent)] text-[var(--pui-accent-fg)] rounded"
                >
                  Generate Design Contract
                </button>
              </div>

              <div>
                <div className="text-xs font-mono text-[var(--pui-text-muted)] mb-1">CONTEXT BRIEF</div>
                <pre className="text-xs font-mono p-3 bg-[var(--pui-bg)] border border-[var(--pui-border)] rounded overflow-auto max-h-48">
                  {JSON.stringify(selected.context_brief, null, 2)}
                </pre>
              </div>

              {spec && (
                <div className="space-y-3">
                  <div className="text-xs font-mono text-[var(--pui-accent)]">
                    PERSONAL DESIGN CONTRACT v{spec.version} ({spec.framework})
                  </div>
                  <pre className="text-xs font-mono p-3 bg-[var(--pui-bg)] border border-[var(--pui-border)] rounded overflow-auto max-h-56">
                    {spec.css_variables}
                  </pre>
                  <pre className="text-xs font-mono p-3 bg-[var(--pui-bg)] border border-[var(--pui-border)] rounded overflow-auto max-h-56">
                    {JSON.stringify(spec.contract, null, 2)}
                  </pre>
                </div>
              )}
            </>
          ) : (
            <div className="text-xs text-[var(--pui-text-muted)] py-8 text-center">
              Select a project to inspect its Context Brief and generate a Personal Design Contract.
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
