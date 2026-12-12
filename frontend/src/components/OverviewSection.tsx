"use client";

import { useEffect, useState } from "react";
import { apiRequest } from "@/lib/api";

interface OverviewData {
  profiles_count: number;
  references_count: number;
  projects_count: number;
  evaluations_count: number;
}

interface HealthData {
  status: string;
  ollama_available: boolean;
}

export function OverviewSection({ onNavigate }: { onNavigate: (tab: string) => void }) {
  const [metrics, setMetrics] = useState<OverviewData | null>(null);
  const [health, setHealth] = useState<HealthData | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    Promise.all([
      apiRequest<OverviewData>("/system/overview"),
      apiRequest<HealthData>("/system/health"),
    ])
      .then(([m, h]) => {
        setMetrics(m);
        setHealth(h);
      })
      .catch((err) => setError(err instanceof Error ? err.message : "Failed to load overview"));
  }, []);

  if (error) {
    return <div className="p-4 border border-red-800 bg-red-950/30 rounded text-sm text-red-300">{error}</div>;
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between border-b border-[var(--pui-border)] pb-4">
        <div>
          <h2 className="text-lg font-semibold">Intelligence Overview</h2>
          <p className="text-sm text-[var(--pui-text-muted)]">
            Separate preference learning from project-context generation.
          </p>
        </div>
        <div className="text-xs font-mono px-2.5 py-1 border border-[var(--pui-border)] rounded bg-[var(--pui-surface)]">
          API: {health ? health.status.toUpperCase() : "..."} · Ollama:{" "}
          {health?.ollama_available ? "CONNECTED" : "HEURISTIC FALLBACK"}
        </div>
      </div>

      <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
        {[
          { label: "Design Profiles", value: metrics?.profiles_count ?? "—", tab: "profiles" },
          { label: "Analyzed References", value: metrics?.references_count ?? "—", tab: "references" },
          { label: "Projects", value: metrics?.projects_count ?? "—", tab: "projects" },
          { label: "Quality Evaluations", value: metrics?.evaluations_count ?? "—", tab: "remix" },
        ].map((item) => (
          <button
            key={item.label}
            type="button"
            onClick={() => onNavigate(item.tab)}
            className="text-left p-4 border border-[var(--pui-border)] bg-[var(--pui-surface)] rounded hover:border-[var(--pui-accent)] transition-colors"
          >
            <div className="text-xs text-[var(--pui-text-muted)]">{item.label}</div>
            <div className="text-2xl font-mono font-semibold mt-1">{item.value}</div>
          </button>
        ))}
      </div>

      <div className="border border-[var(--pui-border)] bg-[var(--pui-surface)] rounded p-5 space-y-3">
        <h3 className="text-sm font-semibold">Core Workflow</h3>
        <div className="grid md:grid-cols-4 gap-3 text-xs">
          <div className="p-3 border border-[var(--pui-border)] rounded bg-[var(--pui-bg)]">
            <div className="font-mono text-[var(--pui-accent)] mb-1">01 · COLLECT</div>
            Upload screenshots, import permitted URLs, or describe target aesthetics to extract Design DNA.
          </div>
          <div className="p-3 border border-[var(--pui-border)] rounded bg-[var(--pui-bg)]">
            <div className="font-mono text-[var(--pui-accent)] mb-1">02 · CALIBRATE</div>
            Complete adaptive pairwise comparisons in Preference Studio to build Bradley-Terry confidence.
          </div>
          <div className="p-3 border border-[var(--pui-border)] rounded bg-[var(--pui-bg)]">
            <div className="font-mono text-[var(--pui-accent)] mb-1">03 · SYNTHESIZE</div>
            Define a Project Context Brief and generate a portable Personal Design Contract + tokens.
          </div>
          <div className="p-3 border border-[var(--pui-border)] rounded bg-[var(--pui-bg)]">
            <div className="font-mono text-[var(--pui-accent)] mb-1">04 · INTEGRATE</div>
            Consume contracts via REST API, CLI, or MCP server in your AI coding agent.
          </div>
        </div>
      </div>
    </div>
  );
}
