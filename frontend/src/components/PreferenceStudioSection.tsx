"use client";

import { useEffect, useState } from "react";
import { apiRequest } from "@/lib/api";

interface TrainingPair {
  profile_id: string;
  dimension: string;
  preference_key: string;
  prompt: string;
  current_confidence: number;
  reason: string;
  option_a: { value: string; label: string; preview: Record<string, unknown> };
  option_b: { value: string; label: string; preview: Record<string, unknown> };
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

function MiniatureSpecimen({ prefKey, value }: { prefKey: string; value: string }) {
  if (prefKey === "theme_mode") {
    const isDark = value === "dark";
    return (
      <div
        className="h-24 p-3 border flex flex-col justify-between"
        style={{
          backgroundColor: isDark ? "#121316" : "#FAFAF8",
          borderColor: isDark ? "#2A2D34" : "#DCD9D0",
          color: isDark ? "#F3F4F6" : "#141413",
        }}
      >
        <div className="flex items-center justify-between text-[10px] font-mono">
          <span>WORKSPACE</span>
          <span style={{ color: isDark ? "#38BDF8" : "#D9480F" }}>ACTIVE</span>
        </div>
        <div className="space-y-1.5">
          <div className="h-2 w-3/4 opacity-80" style={{ backgroundColor: isDark ? "#272A30" : "#E5E2DA" }} />
          <div className="h-2 w-1/2 opacity-60" style={{ backgroundColor: isDark ? "#272A30" : "#E5E2DA" }} />
        </div>
      </div>
    );
  }

  if (prefKey === "information_density") {
    const compact = value === "compact";
    return (
      <div className="h-24 p-2.5 border border-[var(--pui-border)] bg-[var(--pui-bg)] flex flex-col justify-center gap-1">
        {Array.from({ length: compact ? 5 : 2 }).map((_, idx) => (
          <div
            key={idx}
            className={`w-full border border-[var(--pui-border)] bg-[var(--pui-surface)] ${
              compact ? "h-3" : "h-7"
            }`}
          />
        ))}
      </div>
    );
  }

  if (prefKey === "typography_style") {
    const isSerif = value === "editorial_serif";
    return (
      <div className="h-24 p-3 border border-[var(--pui-border)] bg-[var(--pui-bg)] flex flex-col justify-center">
        <div className={isSerif ? "font-display text-2xl" : "text-lg font-semibold tracking-tight"}>
          Design Hierarchy
        </div>
        <div className="text-[11px] text-[var(--pui-text-muted)] mt-1">
          {isSerif ? "Editorial contrast & literary rhythm" : "Precision geometric clarity"}
        </div>
      </div>
    );
  }

  if (prefKey === "navigation_style") {
    const isSidebar = value === "sidebar";
    return (
      <div className="h-24 border border-[var(--pui-border)] bg-[var(--pui-bg)] flex overflow-hidden">
        {isSidebar ? (
          <>
            <div className="w-12 border-r border-[var(--pui-border)] bg-[var(--pui-surface)] p-1.5 space-y-1">
              <div className="h-1.5 bg-[var(--pui-accent)]" />
              <div className="h-1.5 bg-[var(--pui-border)]" />
              <div className="h-1.5 bg-[var(--pui-border)]" />
            </div>
            <div className="flex-1 p-2" />
          </>
        ) : (
          <div className="flex-1 flex flex-col">
            <div className="h-6 border-b border-[var(--pui-border)] bg-[var(--pui-surface)] px-2 flex items-center justify-between">
              <div className="h-1.5 w-10 bg-[var(--pui-border)]" />
              <div className="px-1.5 py-0.5 text-[8px] font-mono border border-[var(--pui-border)]">⌘K</div>
            </div>
            <div className="flex-1" />
          </div>
        )}
      </div>
    );
  }

  if (prefKey === "keyboard_first_navigation") {
    const isKbd = value === "keyboard_first";
    return (
      <div className="h-24 p-3 border border-[var(--pui-border)] bg-[var(--pui-bg)] flex items-center justify-center gap-2">
        {isKbd ? (
          <div className="flex items-center gap-1.5 text-[11px] font-mono">
            <kbd className="px-2 py-1 border border-[var(--pui-border-strong)] bg-[var(--pui-surface)]">⌘K</kbd>
            <kbd className="px-2 py-1 border border-[var(--pui-border-strong)] bg-[var(--pui-surface)]">/</kbd>
            <kbd className="px-2 py-1 border border-[var(--pui-border-strong)] bg-[var(--pui-surface)]">ESC</kbd>
          </div>
        ) : (
          <div className="flex items-center gap-2 text-xs">
            <span className="px-3 py-1 bg-[var(--pui-text)] text-[var(--pui-surface)]">New Item</span>
            <span className="px-3 py-1 border border-[var(--pui-border)] bg-[var(--pui-surface)]">Filter</span>
          </div>
        )}
      </div>
    );
  }

  if (prefKey === "accessibility_contrast_priority") {
    const isAAA = value === "wcag_aaa_high_contrast";
    return (
      <div className="h-24 p-3 border border-[var(--pui-border)] bg-[var(--pui-bg)] flex items-center justify-between">
        <div
          className={`px-3 py-1.5 text-xs font-mono ${
            isAAA ? "bg-[#000000] text-white ring-2 ring-[var(--pui-accent)] ring-offset-2" : "bg-[var(--pui-surface)] border border-[var(--pui-border)]"
          }`}
        >
          {isAAA ? "AAA · 12.6:1 + 2px Focus" : "AA · 5.2:1 Balanced"}
        </div>
      </div>
    );
  }

  if (prefKey === "feedback_and_undo") {
    const isUndo = value === "optimistic_toast_undo";
    return (
      <div className="h-24 p-3 border border-[var(--pui-border)] bg-[var(--pui-bg)] flex items-center justify-center">
        {isUndo ? (
          <div className="px-3 py-1.5 bg-[var(--pui-text)] text-[var(--pui-surface)] text-[11px] font-mono flex items-center gap-3">
            <span>Archived</span>
            <span className="text-[var(--pui-accent)] underline">UNDO</span>
          </div>
        ) : (
          <div className="px-3 py-1.5 bg-[var(--pui-surface)] border border-[var(--pui-border-strong)] text-[11px] flex items-center gap-2">
            <span>Confirm delete?</span>
            <span className="px-1.5 py-0.5 bg-[var(--pui-danger)] text-white text-[10px]">Delete</span>
          </div>
        )}
      </div>
    );
  }

  return (
    <div className="h-24 p-3 border border-[var(--pui-border)] bg-[var(--pui-bg)] flex items-center justify-center">
      <div
        className="px-4 py-2 border border-[var(--pui-text)] bg-[var(--pui-surface)] text-xs font-mono"
        style={{ borderRadius: value.includes("12px") ? "12px" : "2px" }}
      >
        {value.replace(/_/g, " ")}
      </div>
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

  const filteredPrefs = prefs.filter((p) => (dimFilter === "all" ? true : p.dimension === dimFilter));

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

  return (
    <div className="space-y-8">
      <header className="flex flex-col sm:flex-row sm:items-end justify-between border-b border-[var(--pui-border)] pb-4 gap-3">
        <div>
          <div className="text-[10px] font-mono uppercase tracking-[0.18em] text-[var(--pui-accent)]">
            03 · VISUAL, UX &amp; ACCESSIBILITY CALIBRATION
          </div>
          <h1 className="font-display text-4xl mt-1">Preference Studio</h1>
          <p className="text-xs text-[var(--pui-text-muted)] mt-1">
            Calibrates 15+ visual, interaction, workflow, loading, motion, and WCAG accessibility dimensions.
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
              Current Confidence: {Math.round(pair.current_confidence * 100)}%
            </span>
          </div>

          <div className="p-6 space-y-5">
            <div>
              <h2 className="text-base font-medium">{pair.prompt}</h2>
              <p className="text-xs text-[var(--pui-text-muted)] mt-1">{pair.reason}</p>
            </div>

            <div className="grid md:grid-cols-2 gap-5">
              {[
                { opt: pair.option_a, other: pair.option_b },
                { opt: pair.option_b, other: pair.option_a },
              ].map(({ opt, other }) => (
                <button
                  key={opt.value}
                  type="button"
                  disabled={loading}
                  onClick={() => choose(opt.value, other.value)}
                  className="text-left p-4 border border-[var(--pui-border)] hover:border-[var(--pui-text)] transition-colors space-y-3 group"
                >
                  <MiniatureSpecimen prefKey={pair.preference_key} value={opt.value} />
                  <div className="flex items-center justify-between">
                    <span className="text-sm font-medium">{opt.label}</span>
                    <span className="text-[11px] font-mono text-[var(--pui-accent)] opacity-0 group-hover:opacity-100">
                      SELECT →
                    </span>
                  </div>
                </button>
              ))}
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
            Complete a comparison above to record your first preference observation.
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
