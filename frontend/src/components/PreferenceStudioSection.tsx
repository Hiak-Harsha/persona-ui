"use client";

import { useEffect, useState } from "react";
import { apiRequest } from "@/lib/api";

interface TrainingOption {
  value: string;
  label: string;
  subtitle?: string;
  preview: Record<string, string>;
}

interface TrainingPair {
  profile_id: string;
  dimension: string;
  preference_key: string;
  prompt: string;
  current_confidence: number;
  reason: string;
  options?: TrainingOption[];
  option_a?: TrainingOption;
  option_b?: TrainingOption;
}

interface PreferenceItem {
  id: string;
  dimension: string;
  preference_key: string;
  selected_value: { value?: unknown };
  strength: number;
  confidence: number;
  bt_score: number;
  observation_count: number;
  category: string;
  explanation: string;
}

function RichOptionSpecimen({ prefKey, opt }: { prefKey: string; opt: TrainingOption }) {
  const p = opt.preview || {};

  if (prefKey === "surface_philosophy") {
    return (
      <div
        className="h-28 p-3 border flex flex-col justify-between"
        style={{ backgroundColor: p.bg, borderColor: p.fg + "26", color: p.fg }}
      >
        <div className="flex items-center justify-between text-[10px] font-mono">
          <span>SURFACE</span>
          <span className="px-1.5 py-0.5 text-[9px]" style={{ backgroundColor: p.accent, color: p.bg }}>
            ACCENT
          </span>
        </div>
        <div className="p-2 border" style={{ backgroundColor: p.surface, borderColor: p.fg + "22" }}>
          <div className="h-1.5 w-2/3" style={{ backgroundColor: p.fg, opacity: 0.75 }} />
          <div className="h-1.5 w-1/3 mt-1.5" style={{ backgroundColor: p.fg, opacity: 0.35 }} />
        </div>
      </div>
    );
  }

  if (prefKey === "layout_architecture") {
    if (p.layout === "split") {
      return (
        <div className="h-28 border border-[var(--pui-border)] bg-[var(--pui-bg)] flex">
          <div className="w-1/3 border-r border-[var(--pui-border)] p-2 space-y-1.5">
            <div className="h-2 bg-[var(--pui-accent)]" />
            <div className="h-2 bg-[var(--pui-border)]" />
            <div className="h-2 bg-[var(--pui-border)]" />
          </div>
          <div className="flex-1 p-2.5 bg-[var(--pui-surface)] space-y-2">
            <div className="h-3 w-1/2 bg-[var(--pui-text)]/80" />
            <div className="h-12 border border-[var(--pui-border)]" />
          </div>
        </div>
      );
    }
    if (p.layout === "bento") {
      return (
        <div className="h-28 p-2 border border-[var(--pui-border)] bg-[var(--pui-bg)] grid grid-cols-3 grid-rows-2 gap-1.5">
          <div className="col-span-2 row-span-2 border border-[var(--pui-border)] bg-[var(--pui-surface)] p-2">
            <div className="h-2 w-8 bg-[var(--pui-accent)]" />
          </div>
          <div className="border border-[var(--pui-border)] bg-[var(--pui-surface)]" />
          <div className="border border-[var(--pui-border)] bg-[var(--pui-surface)]" />
        </div>
      );
    }
    if (p.layout === "canvas") {
      return (
        <div className="h-28 p-3 border border-[var(--pui-border)] bg-[var(--pui-bg)] flex justify-center">
          <div className="w-2/3 bg-[var(--pui-surface)] border border-[var(--pui-border)] p-2.5 space-y-1.5">
            <div className="h-2.5 w-3/4 bg-[var(--pui-text)]/80" />
            <div className="h-1.5 w-full bg-[var(--pui-border)]" />
            <div className="h-1.5 w-5/6 bg-[var(--pui-border)]" />
          </div>
        </div>
      );
    }
    return (
      <div className="h-28 border border-[var(--pui-border)] bg-[var(--pui-bg)] flex flex-col">
        <div className="flex-1 flex">
          <div className="w-10 border-r border-[var(--pui-border)] bg-[var(--pui-surface)]" />
          <div className="flex-1 p-2" />
        </div>
        <div className="h-6 border-t border-[var(--pui-border)] bg-[var(--pui-surface)] px-2 flex items-center text-[9px] font-mono">
          TELEMETRY
        </div>
      </div>
    );
  }

  if (prefKey === "typography_style") {
    const cls =
      opt.value === "editorial_serif"
        ? "font-display text-2xl"
        : opt.value === "technical_mono"
        ? "font-mono text-base font-semibold"
        : "text-lg font-semibold tracking-tight";
    return (
      <div className="h-28 p-3 border border-[var(--pui-border)] bg-[var(--pui-bg)] flex flex-col justify-center">
        <div className={cls}>Aa Bb · System 01</div>
        <div className="text-[11px] text-[var(--pui-text-muted)] mt-1">{opt.subtitle}</div>
      </div>
    );
  }

  if (prefKey === "data_display_grammar") {
    if (p.data === "table") {
      return (
        <div className="h-28 p-2.5 border border-[var(--pui-border)] bg-[var(--pui-bg)] flex flex-col justify-center gap-1 font-mono text-[9px]">
          <div className="flex justify-between px-2 py-1 bg-[var(--pui-surface)] border border-[var(--pui-border)]">
            <span>SVC-01</span><span>99.98%</span>
          </div>
          <div className="flex justify-between px-2 py-1 bg-[var(--pui-surface)] border border-[var(--pui-border)]">
            <span>SVC-02</span><span>14.2ms</span>
          </div>
          <div className="flex justify-between px-2 py-1 bg-[var(--pui-surface)] border border-[var(--pui-border)]">
            <span>SVC-03</span><span>0 ERR</span>
          </div>
        </div>
      );
    }
    if (p.data === "narrative") {
      return (
        <div className="h-28 p-3 border border-[var(--pui-border)] bg-[var(--pui-bg)] flex flex-col justify-center">
          <div className="font-display text-3xl text-[var(--pui-accent)]">96.2%</div>
          <div className="text-[10px] text-[var(--pui-text-muted)]">WCAG AA verified across 6 surfaces</div>
        </div>
      );
    }
    return (
      <div className="h-28 p-2 border border-[var(--pui-border)] bg-[var(--pui-bg)] grid grid-cols-3 gap-1.5">
        {["TODO", "ACTIVE", "DONE"].map((col) => (
          <div key={col} className="border border-[var(--pui-border)] bg-[var(--pui-surface)] p-1 text-[8px] font-mono">
            {col}
          </div>
        ))}
      </div>
    );
  }

  return (
    <div className="h-28 p-3 border border-[var(--pui-border)] bg-[var(--pui-bg)] flex flex-col justify-center items-start gap-1.5">
      <span className="px-2 py-0.5 text-[10px] font-mono border border-[var(--pui-text)] bg-[var(--pui-surface)]">
        {opt.value.replace(/_/g, " ")}
      </span>
      <span className="text-[11px] text-[var(--pui-text-muted)]">{opt.subtitle || opt.label}</span>
    </div>
  );
}

export function PreferenceStudioSection() {
  const [pair, setPair] = useState<TrainingPair | null>(null);
  const [prefs, setPrefs] = useState<PreferenceItem[]>([]);
  const [dimFilter, setDimFilter] = useState<"all" | "visual" | "ux">("all");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function loadData() {
    try {
      const [nextPair, myPrefs] = await Promise.all([
        apiRequest<TrainingPair>("/preferences/training/next"),
        apiRequest<PreferenceItem[]>("/profiles/me/preferences"),
      ]);
      setPair(nextPair);
      setPrefs(myPrefs);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to load Preference Studio");
    }
  }

  useEffect(() => {
    loadData();
  }, []);

  async function choose(winner: string, loser: string) {
    if (!pair) return;
    setLoading(true);
    setError(null);
    try {
      await apiRequest("/preferences/training/compare", {
        method: "POST",
        body: JSON.stringify({
          profile_id: pair.profile_id,
          dimension: pair.dimension,
          preference_key: pair.preference_key,
          winner_value: winner,
          loser_value: loser,
        }),
      });
      await loadData();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Comparison failed");
    } finally {
      setLoading(false);
    }
  }

  async function chooseMulti(winner: string, losers: string[]) {
    if (!pair) return;
    setLoading(true);
    setError(null);
    try {
      for (const loser of losers) {
        await apiRequest("/preferences/training/compare", {
          method: "POST",
          body: JSON.stringify({
            profile_id: pair.profile_id,
            dimension: pair.dimension,
            preference_key: pair.preference_key,
            winner_value: winner,
            loser_value: loser,
          }),
        });
      }
      await loadData();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Comparison failed");
    } finally {
      setLoading(false);
    }
  }

  async function exportPersonaJson() {
    try {
      const me = await apiRequest<{ id: string }>("/profiles/me");
      const exported = await apiRequest<Record<string, unknown>>(`/profiles/${me.id}/export`);
      const blob = new Blob([JSON.stringify(exported, null, 2)], { type: "application/json" });
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = "persona.json";
      a.click();
      URL.revokeObjectURL(url);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Export failed");
    }
  }

  const options =
    pair?.options && pair.options.length > 0
      ? pair.options
      : [pair?.option_a, pair?.option_b].filter((x): x is TrainingOption => Boolean(x));

  const filteredPrefs = prefs.filter((p) => (dimFilter === "all" ? true : p.dimension === dimFilter));

  return (
    <div className="space-y-8">
      <header className="flex flex-col sm:flex-row sm:items-end justify-between border-b border-[var(--pui-border)] pb-4 gap-3">
        <div>
          <div className="text-[10px] font-mono uppercase tracking-[0.18em] text-[var(--pui-accent)]">
            03 · MULTI-OPTION VISUAL, UX &amp; ACCESSIBILITY CALIBRATION
          </div>
          <h1 className="font-display text-4xl mt-1">Preference Studio</h1>
          <p className="text-xs text-[var(--pui-text-muted)] mt-1">
            Compare diverse industry paradigms across layout, surface philosophy, interaction, data grammar, and motion.
          </p>
        </div>
        <button
          type="button"
          onClick={exportPersonaJson}
          className="px-3 py-1.5 text-[11px] font-mono uppercase tracking-wider border border-[var(--pui-border)] bg-[var(--pui-surface)] hover:border-[var(--pui-text)] shrink-0"
        >
          Export .persona.json
        </button>
      </header>

      {error && <div className="p-3 border border-red-200 bg-red-50 text-xs text-[var(--pui-danger)]">{error}</div>}

      {pair && (
        <div className="border border-[var(--pui-border)] bg-[var(--pui-surface)]">
          <div className="px-5 py-3 border-b border-[var(--pui-border)] flex items-center justify-between bg-[var(--pui-bg)]">
            <span className="text-[11px] font-mono uppercase text-[var(--pui-accent)]">
              {pair.dimension} / {pair.preference_key}
            </span>
            <span className="text-[11px] font-mono text-[var(--pui-text-muted)]">
              Confidence: {Math.round(pair.current_confidence * 100)}%
            </span>
          </div>

          <div className="p-6 space-y-5">
            <div>
              <h2 className="text-base font-medium">{pair.prompt}</h2>
              <p className="text-xs text-[var(--pui-text-muted)] mt-1">{pair.reason}</p>
            </div>

            <div className={`grid gap-4 ${options.length >= 3 ? "md:grid-cols-2 lg:grid-cols-4" : "md:grid-cols-2"}`}>
              {options.map((opt) => {
                const losers = options.filter((o) => o.value !== opt.value).map((o) => o.value);
                return (
                  <button
                    key={opt.value}
                    type="button"
                    disabled={loading}
                    onClick={() => (losers.length > 0 ? chooseMulti(opt.value, losers) : choose(opt.value, opt.value))}
                    className="text-left p-3.5 border border-[var(--pui-border)] hover:border-[var(--pui-text)] transition-colors space-y-3 group flex flex-col justify-between"
                  >
                    <RichOptionSpecimen prefKey={pair.preference_key} opt={opt} />
                    <div>
                      <div className="text-xs font-medium">{opt.label}</div>
                      {opt.subtitle && (
                        <div className="text-[11px] text-[var(--pui-text-muted)] mt-0.5">{opt.subtitle}</div>
                      )}
                      <div className="mt-2 text-[10px] font-mono text-[var(--pui-accent)] opacity-0 group-hover:opacity-100">
                        CHOOSE THIS PARADIGM →
                      </div>
                    </div>
                  </button>
                );
              })}
            </div>
          </div>
        </div>
      )}

      <div className="border border-[var(--pui-border)] bg-[var(--pui-surface)]">
        <div className="px-5 py-3 border-b border-[var(--pui-border)] flex flex-wrap items-center justify-between gap-2">
          <span className="text-[11px] font-mono uppercase tracking-wider text-[var(--pui-text-muted)]">
            Learned Preferences Ledger ({filteredPrefs.length})
          </span>
          <div className="flex gap-1.5">
            {(["all", "visual", "ux"] as const).map((d) => (
              <button
                key={d}
                type="button"
                onClick={() => setDimFilter(d)}
                className={`px-2 py-0.5 text-[10px] font-mono uppercase border ${
                  dimFilter === d
                    ? "border-[var(--pui-accent)] text-[var(--pui-accent)]"
                    : "border-[var(--pui-border)] text-[var(--pui-text-muted)]"
                }`}
              >
                {d}
              </button>
            ))}
          </div>
        </div>
        {filteredPrefs.length === 0 ? (
          <div className="p-6 text-xs text-[var(--pui-text-muted)]">
            Select a design paradigm above to start calibrating your Personal Design Profile.
          </div>
        ) : (
          <div className="divide-y divide-[var(--pui-border)]">
            {filteredPrefs.map((p) => (
              <div key={p.id} className="p-4 flex flex-col sm:flex-row sm:items-center justify-between gap-3">
                <div>
                  <div className="text-xs font-mono">
                    <span className="text-[var(--pui-text-muted)]">[{p.dimension}]</span>{" "}
                    <span className="text-[var(--pui-accent)]">{p.preference_key}</span> ={" "}
                    <span className="font-semibold">{String(p.selected_value?.value ?? p.selected_value)}</span>
                  </div>
                  <div className="text-xs text-[var(--pui-text-muted)] mt-0.5">{p.explanation}</div>
                </div>
                <div className="flex items-center gap-4 text-[11px] font-mono text-[var(--pui-text-muted)] shrink-0">
                  <span>Conf {Math.round(p.confidence * 100)}%</span>
                  <span>BT {p.bt_score}</span>
                  <span>Obs {p.observation_count}</span>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
