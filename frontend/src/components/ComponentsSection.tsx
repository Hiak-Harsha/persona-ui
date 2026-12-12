"use client";

import { useEffect, useState } from "react";
import { apiRequest } from "@/lib/api";

interface ComponentSummary {
  id: string;
  name: string;
  component_type: string;
  description: string;
  variants: string[];
  version: number;
  interaction_contract: Record<string, unknown>;
  accessibility_contract: Record<string, unknown>;
}

interface ComponentDetail extends ComponentSummary {
  token_bindings: Record<string, unknown>;
  code_artifact: string;
}

export function ComponentsSection() {
  const [items, setItems] = useState<ComponentSummary[]>([]);
  const [selected, setSelected] = useState<ComponentDetail | null>(null);
  const [name, setName] = useState("");
  const [compType, setCompType] = useState("command_palette");
  const [description, setDescription] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function loadList() {
    try {
      const data = await apiRequest<ComponentSummary[]>("/components");
      setItems(data);
      if (data.length > 0 && !selected) {
        selectItem(data[0].id);
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to load components");
    }
  }

  async function selectItem(id: string) {
    try {
      const detail = await apiRequest<ComponentDetail>(`/components/${id}`);
      setSelected(detail);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to load component detail");
    }
  }

  useEffect(() => {
    loadList();
  }, []);

  async function handleCreate(e: React.FormEvent) {
    e.preventDefault();
    setLoading(true);
    setError(null);
    try {
      const created = await apiRequest<{ id: string }>("/components", {
        method: "POST",
        body: JSON.stringify({
          name,
          component_type: compType,
          description,
          framework: "react",
        }),
      });
      setName("");
      setDescription("");
      await loadList();
      await selectItem(created.id);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to create component");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="space-y-6">
      <header className="border-b border-[var(--pui-border)] pb-4">
        <div className="text-[10px] font-mono uppercase tracking-[0.18em] text-[var(--pui-accent)]">
          06 · PERSONAL COMPONENT INTELLIGENCE
        </div>
        <h1 className="font-display text-4xl mt-1">Component Library</h1>
      </header>

      {error && <div className="p-3 border border-red-200 bg-red-50 text-xs text-[var(--pui-danger)]">{error}</div>}

      <form
        onSubmit={handleCreate}
        className="p-5 border border-[var(--pui-border)] bg-[var(--pui-surface)] grid md:grid-cols-4 gap-3 items-end"
      >
        <div>
          <label className="block text-[10px] font-mono uppercase text-[var(--pui-text-muted)] mb-1">
            Component Name
          </label>
          <input
            type="text"
            required
            placeholder="CommandBar"
            value={name}
            onChange={(e) => setName(e.target.value)}
            className="w-full px-3 py-1.5 text-xs bg-[var(--pui-bg)] border border-[var(--pui-border)] rounded-[2px]"
          />
        </div>
        <div>
          <label className="block text-[10px] font-mono uppercase text-[var(--pui-text-muted)] mb-1">Type</label>
          <select
            value={compType}
            onChange={(e) => setCompType(e.target.value)}
            className="w-full px-3 py-1.5 text-xs bg-[var(--pui-bg)] border border-[var(--pui-border)] rounded-[2px]"
          >
            <option value="command_palette">Command Palette</option>
            <option value="sidebar">Sidebar</option>
            <option value="table">Data Table</option>
            <option value="button">Button</option>
            <option value="form">Form</option>
            <option value="empty_state">Empty State</option>
          </select>
        </div>
        <div>
          <label className="block text-[10px] font-mono uppercase text-[var(--pui-text-muted)] mb-1">
            Behavior Note
          </label>
          <input
            type="text"
            placeholder="Keyboard-first with Escape close"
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
          Register Component →
        </button>
      </form>

      <div className="grid md:grid-cols-12 border border-[var(--pui-border)] bg-[var(--pui-surface)] divide-y md:divide-y-0 md:divide-x divide-[var(--pui-border)]">
        <div className="md:col-span-4 divide-y divide-[var(--pui-border)]">
          <div className="px-4 py-2.5 text-[10px] font-mono uppercase tracking-wider text-[var(--pui-text-muted)] bg-[var(--pui-bg)]">
            Registry ({items.length})
          </div>
          {items.length === 0 ? (
            <div className="p-6 text-xs text-[var(--pui-text-muted)]">
              No components registered yet. Create one above to generate token-bound React contracts.
            </div>
          ) : (
            items.map((c) => (
              <button
                key={c.id}
                type="button"
                onClick={() => selectItem(c.id)}
                className={`w-full text-left px-4 py-3 text-xs ${
                  selected?.id === c.id
                    ? "bg-[var(--pui-bg)] border-l-2 border-l-[var(--pui-accent)]"
                    : "hover:bg-[var(--pui-bg)]/50"
                }`}
              >
                <div className="font-medium">{c.name}</div>
                <div className="font-mono text-[11px] text-[var(--pui-text-muted)] mt-0.5">
                  {c.component_type} · v{c.version}
                </div>
              </button>
            ))
          )}
        </div>

        <div className="md:col-span-8 p-6 space-y-5">
          {selected ? (
            <>
              <div className="border-b border-[var(--pui-border)] pb-3">
                <h2 className="font-display text-2xl">{selected.name}</h2>
                <div className="text-[11px] font-mono text-[var(--pui-text-muted)]">
                  Type: {selected.component_type} · Variants: {selected.variants.join(", ")}
                </div>
              </div>

              <div className="grid sm:grid-cols-2 gap-4">
                <div className="p-4 border border-[var(--pui-border)] bg-[var(--pui-bg)]">
                  <div className="text-[10px] font-mono uppercase text-[var(--pui-text-muted)] mb-1">
                    Interaction Contract
                  </div>
                  <pre className="text-[11px] font-mono overflow-auto">
                    {JSON.stringify(selected.interaction_contract, null, 2)}
                  </pre>
                </div>
                <div className="p-4 border border-[var(--pui-border)] bg-[var(--pui-bg)]">
                  <div className="text-[10px] font-mono uppercase text-[var(--pui-text-muted)] mb-1">
                    Accessibility Contract
                  </div>
                  <pre className="text-[11px] font-mono overflow-auto">
                    {JSON.stringify(selected.accessibility_contract, null, 2)}
                  </pre>
                </div>
              </div>

              <div>
                <div className="text-[10px] font-mono uppercase text-[var(--pui-text-muted)] mb-1">
                  Token-Bound React Artifact
                </div>
                <pre className="text-xs font-mono p-4 bg-[var(--pui-bg)] border border-[var(--pui-border)] overflow-auto max-h-64">
                  {selected.code_artifact}
                </pre>
              </div>
            </>
          ) : (
            <div className="text-xs text-[var(--pui-text-muted)] py-12 text-center">
              Select a component to inspect its interaction, accessibility, and code contracts.
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
