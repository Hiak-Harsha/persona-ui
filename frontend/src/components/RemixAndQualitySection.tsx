"use client";

import { useEffect, useState } from "react";
import { apiRequest } from "@/lib/api";

interface EvalResult {
  evaluation_id: string;
  overall_score: number;
  dimension_scores: Record<string, number>;
  anti_patterns_detected: Array<{ pattern: string; detail: string }>;
  evidence: Array<{ check: string; measured_value: unknown; threshold: string; passed: boolean }>;
  recommendations: string[];
}

export function RemixAndQualitySection() {
  const [projects, setProjects] = useState<Array<{ id: string; name: string }>>([]);
  const [refs, setRefs] = useState<Array<{ id: string; title: string }>>([]);
  const [selectedProjectId, setSelectedProjectId] = useState("");
  const [selectedRefIds, setSelectedRefIds] = useState<string[]>([]);
  const [instruction, setInstruction] = useState("Make it compact and keep high contrast");
  const [remixResult, setRemixResult] = useState<Record<string, unknown> | null>(null);
  const [evalResult, setEvalResult] = useState<EvalResult | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    Promise.all([
      apiRequest<Array<{ id: string; name: string }>>("/projects"),
      apiRequest<Array<{ id: string; title: string }>>("/references"),
    ])
      .then(([p, r]) => {
        setProjects(p);
        setRefs(r);
        if (p.length > 0) setSelectedProjectId(p[0].id);
        if (r.length > 0) setSelectedRefIds(r.slice(0, 2).map((x) => x.id));
      })
      .catch((err) => setError(err instanceof Error ? err.message : "Failed to load data"));
  }, []);

  async function runRemix() {
    if (selectedRefIds.length === 0) return;
    setError(null);
    try {
      const res = await apiRequest<Record<string, unknown>>("/designs/remix", {
        method: "POST",
        body: JSON.stringify({
          project_id: selectedProjectId || null,
          reference_ids: selectedRefIds,
          instruction,
        }),
      });
      setRemixResult(res);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Remix failed");
    }
  }

  async function runEvaluate() {
    if (!selectedProjectId) return;
    setError(null);
    try {
      const res = await apiRequest<EvalResult>("/designs/evaluate", {
        method: "POST",
        body: JSON.stringify({ project_id: selectedProjectId }),
      });
      setEvalResult(res);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Evaluation failed (generate a contract first)");
    }
  }

  return (
    <div className="space-y-6">
      <div className="border-b border-[var(--pui-border)] pb-3">
        <h2 className="text-lg font-semibold">Remix Studio & Quality Evaluation</h2>
        <p className="text-sm text-[var(--pui-text-muted)]">
          Combine Design DNA with conflict detection and run evidence-based WCAG + anti-slop audits.
        </p>
      </div>

      {error && <div className="p-3 border border-red-800 bg-red-950/30 rounded text-xs text-red-300">{error}</div>}

      <div className="grid md:grid-cols-2 gap-4">
        <div className="p-4 border border-[var(--pui-border)] bg-[var(--pui-surface)] rounded space-y-3">
          <div className="text-xs font-mono uppercase text-[var(--pui-accent)]">Design DNA Remix</div>
          <div className="space-y-1">
            {refs.map((r) => (
              <label key={r.id} className="flex items-center gap-2 text-xs">
                <input
                  type="checkbox"
                  checked={selectedRefIds.includes(r.id)}
                  onChange={(e) =>
                    setSelectedRefIds((prev) =>
                      e.target.checked ? [...prev, r.id] : prev.filter((id) => id !== r.id)
                    )
                  }
                />
                <span>{r.title}</span>
              </label>
            ))}
          </div>
          <input
            type="text"
            value={instruction}
            onChange={(e) => setInstruction(e.target.value)}
            className="w-full px-3 py-1.5 text-sm bg-[var(--pui-bg)] border border-[var(--pui-border)] rounded"
          />
          <button
            type="button"
            onClick={runRemix}
            disabled={selectedRefIds.length === 0}
            className="px-3 py-1.5 text-xs font-medium bg-[var(--pui-accent)] text-[var(--pui-accent-fg)] rounded disabled:opacity-40"
          >
            Execute Remix
          </button>
          {remixResult && (
            <pre className="text-xs font-mono p-3 bg-[var(--pui-bg)] border border-[var(--pui-border)] rounded overflow-auto max-h-60">
              {JSON.stringify(remixResult, null, 2)}
            </pre>
          )}
        </div>

        <div className="p-4 border border-[var(--pui-border)] bg-[var(--pui-surface)] rounded space-y-3">
          <div className="text-xs font-mono uppercase text-[var(--pui-accent)]">Quality & Anti-Slop Audit</div>
          <select
            value={selectedProjectId}
            onChange={(e) => setSelectedProjectId(e.target.value)}
            className="w-full px-3 py-1.5 text-sm bg-[var(--pui-bg)] border border-[var(--pui-border)] rounded"
          >
            {projects.map((p) => (
              <option key={p.id} value={p.id}>
                {p.name}
              </option>
            ))}
          </select>
          <button
            type="button"
            onClick={runEvaluate}
            disabled={!selectedProjectId}
            className="px-3 py-1.5 text-xs font-medium border border-[var(--pui-accent)] text-[var(--pui-accent)] rounded disabled:opacity-40"
          >
            Run Evidence Audit
          </button>
          {evalResult && (
            <div className="space-y-2 text-xs">
              <div className="font-mono text-sm">
                Overall Score: <span className="text-[var(--pui-accent)]">{evalResult.overall_score}/100</span>
              </div>
              <pre className="font-mono p-3 bg-[var(--pui-bg)] border border-[var(--pui-border)] rounded overflow-auto max-h-60">
                {JSON.stringify(evalResult, null, 2)}
              </pre>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
