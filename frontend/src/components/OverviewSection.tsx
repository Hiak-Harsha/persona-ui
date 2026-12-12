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
    return <div className="p-4 border border-red-200 bg-red-50 text-xs text-[var(--pui-danger)]">{error}</div>;
  }

  return (
    <div className="space-y-8">
      <header className="flex flex-col sm:flex-row sm:items-end justify-between border-b border-[var(--pui-border)] pb-5 gap-3">
        <div>
          <div className="text-[10px] font-mono uppercase tracking-[0.18em] text-[var(--pui-accent)]">
            01 · WORKSPACE INDEX
          </div>
          <h1 className="font-display text-4xl mt-1">Design Intelligence</h1>
        </div>
        <div className="text-[11px] font-mono px-3 py-1.5 border border-[var(--pui-border)] bg-[var(--pui-surface)]">
          API: {health ? health.status.toUpperCase() : "..."} · OLLAMA:{" "}
          <span className={health?.ollama_available ? "text-[var(--pui-ok)]" : "text-[var(--pui-text-muted)]"}>
            {health ? (health.ollama_available ? "ONLINE" : "FALLBACK") : "..."}
          </span>
        </div>
      </header>

      {/* Architectural 4-column hairline ledger (not rounded cards) */}
      <div className="grid grid-cols-2 lg:grid-cols-4 border border-[var(--pui-border)] bg-[var(--pui-surface)] divide-y sm:divide-y-0 sm:divide-x divide-[var(--pui-border)]">
        {[
          { label: "Design Profiles", value: metrics?.profiles_count ?? "—", tab: "preferences" },
          { label: "Analyzed References", value: metrics?.references_count ?? "—", tab: "references" },
          { label: "Active Projects", value: metrics?.projects_count ?? "—", tab: "projects" },
          { label: "Quality Audits", value: metrics?.evaluations_count ?? "—", tab: "remix" },
        ].map((item) => (
          <button
            key={item.label}
            type="button"
            onClick={() => onNavigate(item.tab)}
            className="text-left p-5 hover:bg-[var(--pui-bg)] transition-colors group"
          >
            <div className="text-[11px] font-mono uppercase text-[var(--pui-text-muted)] group-hover:text-[var(--pui-accent)]">
              {item.label}
            </div>
            <div className="font-display text-4xl mt-2">{item.value}</div>
          </button>
        ))}
      </div>

      {/* Pipeline table */}
      <div className="border border-[var(--pui-border)] bg-[var(--pui-surface)]">
        <div className="px-5 py-3 border-b border-[var(--pui-border)] text-[11px] font-mono uppercase tracking-wider text-[var(--pui-text-muted)]">
          Operating Sequence
        </div>
        <div className="divide-y divide-[var(--pui-border)]">
          {[
            {
              step: "01",
              title: "Ingest & Extract Design DNA",
              desc: "Upload screenshots or describe interfaces. Static screenshots explicitly mark unobservable interactions as unknown.",
              action: "Open Reference DNA →",
              tab: "references",
            },
            {
              step: "02",
              title: "Calibrate Preference Model",
              desc: "Run isolated pairwise comparisons to update Bradley-Terry scores, strength, and confidence.",
              action: "Open Preference Studio →",
              tab: "preferences",
            },
            {
              step: "03",
              title: "Synthesize Personal Design Contract",
              desc: "Combine Global Preferences with Project Context Intelligence to emit tokens, CSS, and UX rules.",
              action: "Open Projects →",
              tab: "projects",
            },
            {
              step: "04",
              title: "Audit & Connect Coding Agents",
              desc: "Run WCAG + anti-slop audits and expose contracts over REST, CLI, or stdio MCP.",
              action: "Open Integrations →",
              tab: "integrations",
            },
          ].map((row) => (
            <div key={row.step} className="p-5 flex flex-col sm:flex-row sm:items-center justify-between gap-4">
              <div className="flex gap-4">
                <span className="font-mono text-xs text-[var(--pui-accent)] pt-0.5">{row.step}</span>
                <div>
                  <div className="text-sm font-medium">{row.title}</div>
                  <div className="text-xs text-[var(--pui-text-muted)] mt-0.5 max-w-xl">{row.desc}</div>
                </div>
              </div>
              <button
                type="button"
                onClick={() => onNavigate(row.tab)}
                className="text-xs font-mono text-[var(--pui-text)] hover:text-[var(--pui-accent)] shrink-0"
              >
                {row.action}
              </button>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
