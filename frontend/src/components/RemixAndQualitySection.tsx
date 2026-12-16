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

interface RemixResult {
  remix_id: string;
  conflicts_detected: Array<{ code: string; severity: string; message: string }>;
  provenance: Record<string, unknown>;
}

export function RemixAndQualitySection() {
  const [projects, setProjects] = useState<Array<{ id: string; name: string }>>([]);
  const [refs, setRefs] = useState<Array<{ id: string; title: string }>>([]);
  const [selectedProjectId, setSelectedProjectId] = useState("");
  const [selectedRefIds, setSelectedRefIds] = useState<string[]>([]);
  const [instruction, setInstruction] = useState("Make it compact and keep high contrast");
  const [auditUrl, setAuditUrl] = useState("http://127.0.0.1:3000");
  const [auditHtml, setAuditHtml] = useState("");
  const [useBrowser, setUseBrowser] = useState(false);
  const [remixResult, setRemixResult] = useState<RemixResult | null>(null);
  const [evalResult, setEvalResult] = useState<EvalResult | null>(null);
  const [urlAuditResult, setUrlAuditResult] = useState<EvalResult | null>(null);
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
      const res = await apiRequest<RemixResult>("/designs/remix", {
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

  async function runUrlAudit() {
    if (!auditUrl.trim() && !auditHtml.trim()) return;
    setError(null);
    try {
      const res = await apiRequest<EvalResult>("/designs/audit-url", {
        method: "POST",
        body: JSON.stringify({
          project_id: selectedProjectId || null,
          url: auditUrl || "https://example.com",
          html_snapshot: auditHtml,
          use_browser: useBrowser,
        }),
      });
      setUrlAuditResult(res);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Live URL / HTML audit failed");
    }
  }

  return (
    <div className="space-y-6">
      <header className="border-b border-[var(--pui-border)] pb-4">
        <div className="text-[10px] font-mono uppercase tracking-[0.18em] text-[var(--pui-accent)]">
          05 · COMPOSITION &amp; ANTI-SLOP AUDIT
        </div>
        <h1 className="font-display text-4xl mt-1">Remix &amp; Quality Evaluation</h1>
      </header>

      {error && <div className="p-3 border border-red-200 bg-red-50 text-xs text-[var(--pui-danger)]">{error}</div>}

      <div className="grid md:grid-cols-2 border border-[var(--pui-border)] bg-[var(--pui-surface)] divide-y md:divide-y-0 md:divide-x divide-[var(--pui-border)]">
        <div className="p-6 space-y-4">
          <div className="text-[11px] font-mono uppercase text-[var(--pui-accent)]">Design DNA Remix</div>
          <div className="space-y-1.5">
            {refs.length === 0 ? (
              <div className="text-xs text-[var(--pui-text-muted)]">Add references first to remix them.</div>
            ) : (
              refs.map((r) => (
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
              ))
            )}
          </div>
          <input
            type="text"
            value={instruction}
            onChange={(e) => setInstruction(e.target.value)}
            className="w-full px-3 py-1.5 text-xs bg-[var(--pui-bg)] border border-[var(--pui-border)] rounded-[2px]"
          />
          <button
            type="button"
            onClick={runRemix}
            disabled={selectedRefIds.length === 0}
            className="px-4 py-1.5 text-[11px] font-mono uppercase tracking-wider bg-[var(--pui-text)] text-[var(--pui-surface)] rounded-[2px] disabled:opacity-40"
          >
            Execute Remix →
          </button>

          {remixResult && (
            <div className="space-y-2 pt-2 border-t border-[var(--pui-border)]">
              <div className="text-[11px] font-mono">
                Conflicts Detected: {remixResult.conflicts_detected.length}
              </div>
              {remixResult.conflicts_detected.map((c) => (
                <div key={c.code} className="p-2.5 border border-amber-300 bg-amber-50 text-xs">
                  <span className="font-mono font-semibold">{c.code}</span>: {c.message}
                </div>
              ))}
              {remixResult.provenance && (
                <details className="text-[11px] font-mono text-[var(--pui-text-muted)]">
                  <summary className="cursor-pointer">Provenance &amp; Selected Sources</summary>
                  <pre className="mt-1 p-2 bg-[var(--pui-bg)] border border-[var(--pui-border)] overflow-x-auto">
                    {JSON.stringify(remixResult.provenance, null, 2)}
                  </pre>
                </details>
              )}
            </div>
          )}
        </div>

        <div className="p-6 space-y-4">
          <div className="text-[11px] font-mono uppercase text-[var(--pui-accent)]">WCAG &amp; Anti-Slop Audit</div>
          <select
            value={selectedProjectId}
            onChange={(e) => setSelectedProjectId(e.target.value)}
            className="w-full px-3 py-1.5 text-xs bg-[var(--pui-bg)] border border-[var(--pui-border)] rounded-[2px]"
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
            className="px-4 py-1.5 text-[11px] font-mono uppercase tracking-wider border border-[var(--pui-text)] text-[var(--pui-text)] rounded-[2px] hover:bg-[var(--pui-text)] hover:text-[var(--pui-surface)] disabled:opacity-40"
          >
            Run Evidence Audit
          </button>

          {evalResult && (
            <div className="space-y-4 pt-2 border-t border-[var(--pui-border)]">
              <div className="flex items-baseline justify-between">
                <span className="text-xs font-mono text-[var(--pui-text-muted)]">OVERALL SCORE</span>
                <span className="font-display text-4xl">{evalResult.overall_score}/100</span>
              </div>

              <div className="space-y-2">
                {Object.entries(evalResult.dimension_scores).map(([dim, score]) => (
                  <div key={dim} className="flex items-center gap-3 text-xs">
                    <span className="w-36 font-mono text-[11px] text-[var(--pui-text-muted)]">{dim}</span>
                    <div className="flex-1 h-1.5 bg-[var(--pui-surface-muted)]">
                      <div className="h-full bg-[var(--pui-ok)]" style={{ width: `${score}%` }} />
                    </div>
                    <span className="w-8 text-right font-mono text-[11px]">{score}</span>
                  </div>
                ))}
              </div>

              <div className="space-y-1.5">
                {evalResult.evidence.map((ev) => (
                  <div key={ev.check} className="flex items-center justify-between text-xs p-2 bg-[var(--pui-bg)] border border-[var(--pui-border)]">
                    <span className="font-mono text-[11px]">{ev.check}</span>
                    <span className={`font-mono text-[11px] ${ev.passed ? "text-[var(--pui-ok)]" : "text-[var(--pui-danger)]"}`}>
                      {ev.passed ? "PASS" : "FAIL"} ({String(ev.measured_value)})
                    </span>
                  </div>
                ))}
              </div>

              {evalResult.anti_patterns_detected.length > 0 && (
                <div className="space-y-1.5">
                  <div className="text-[10px] font-mono uppercase text-[var(--pui-danger)]">Anti-Patterns Detected</div>
                  {evalResult.anti_patterns_detected.map((ap) => (
                    <div key={ap.pattern} className="p-2 border border-red-200 bg-red-50 text-xs">
                      <span className="font-mono font-semibold">{ap.pattern}</span>: {ap.detail}
                    </div>
                  ))}
                </div>
              )}

              {evalResult.recommendations.length > 0 && (
                <div className="space-y-1">
                  <div className="text-[10px] font-mono uppercase text-[var(--pui-accent)]">Actionable Recommendations</div>
                  <ul className="list-disc pl-4 space-y-1 text-xs">
                    {evalResult.recommendations.map((rec, i) => (
                      <li key={i}>{rec}</li>
                    ))}
                  </ul>
                </div>
              )}
            </div>
          )}
        </div>
      </div>

      {/* Live URL & Rendered HTML Audit */}
      <div className="border border-[var(--pui-border)] bg-[var(--pui-surface)] p-6 space-y-4">
        <div className="text-[11px] font-mono uppercase text-[var(--pui-accent)]">
          Rendered Interface &amp; Live URL Audit
        </div>
        <div className="grid md:grid-cols-2 gap-3">
          <input
            type="url"
            value={auditUrl}
            onChange={(e) => setAuditUrl(e.target.value)}
            placeholder="https://example.com or http://127.0.0.1:3000"
            aria-label="Target URL to audit"
            className="px-3 py-1.5 text-xs bg-[var(--pui-bg)] border border-[var(--pui-border)] rounded-[2px]"
          />
          <label className="flex items-center gap-2 text-xs">
            <input type="checkbox" checked={useBrowser} onChange={(e) => setUseBrowser(e.target.checked)} />
            <span>Use Playwright headless browser inspection (when available)</span>
          </label>
        </div>
        <textarea
          rows={3}
          value={auditHtml}
          onChange={(e) => setAuditHtml(e.target.value)}
          placeholder="Optional: paste rendered HTML snapshot to audit directly..."
          aria-label="Rendered HTML snapshot"
          className="w-full px-3 py-2 text-xs font-mono bg-[var(--pui-bg)] border border-[var(--pui-border)] rounded-[2px]"
        />
        <button
          type="button"
          onClick={runUrlAudit}
          className="px-4 py-1.5 text-[11px] font-mono uppercase tracking-wider bg-[var(--pui-text)] text-[var(--pui-surface)] rounded-[2px] hover:bg-[var(--pui-accent)]"
        >
          Audit Rendered UI →
        </button>

        {urlAuditResult && (
          <div className="pt-3 border-t border-[var(--pui-border)] space-y-3">
            <div className="flex items-baseline justify-between">
              <span className="text-xs font-mono text-[var(--pui-text-muted)]">RENDERED AUDIT SCORE</span>
              <span className="font-display text-3xl">{urlAuditResult.overall_score}/100</span>
            </div>
            <div className="grid sm:grid-cols-2 gap-2">
              {urlAuditResult.evidence.map((ev) => (
                <div key={ev.check} className="flex items-center justify-between text-xs p-2 bg-[var(--pui-bg)] border border-[var(--pui-border)]">
                  <span className="font-mono text-[11px]">{ev.check}</span>
                  <span className={`font-mono text-[11px] ${ev.passed ? "text-[var(--pui-ok)]" : "text-[var(--pui-danger)]"}`}>
                    {ev.passed ? "PASS" : "FAIL"}
                  </span>
                </div>
              ))}
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
