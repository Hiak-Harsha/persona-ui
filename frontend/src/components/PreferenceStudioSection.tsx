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

export function PreferenceStudioSection() {
  const [pair, setPair] = useState<TrainingPair | null>(null);
  const [prefs, setPrefs] = useState<PreferenceItem[]>([]);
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

  return (
    <div className="space-y-6">
      <div className="border-b border-[var(--pui-border)] pb-3">
        <h2 className="text-lg font-semibold">Interactive Preference Studio</h2>
        <p className="text-sm text-[var(--pui-text-muted)]">
          Isolate one design dimension at a time. Updates Bradley-Terry ranking and confidence transparently.
        </p>
      </div>

      {error && <div className="p-3 border border-red-800 bg-red-950/30 rounded text-xs text-red-300">{error}</div>}

      {pair && (
        <div className="border border-[var(--pui-border)] bg-[var(--pui-surface)] rounded p-5 space-y-4">
          <div className="flex items-center justify-between">
            <span className="text-xs font-mono uppercase text-[var(--pui-accent)]">
              Dimension: {pair.dimension} / {pair.preference_key}
            </span>
            <span className="text-xs font-mono text-[var(--pui-text-muted)]">
              Confidence: {pair.current_confidence}
            </span>
          </div>
          <div className="text-base font-medium">{pair.prompt}</div>
          <div className="text-xs text-[var(--pui-text-muted)]">{pair.reason}</div>

          <div className="grid md:grid-cols-2 gap-4">
            {[
              { opt: pair.option_a, other: pair.option_b },
              { opt: pair.option_b, other: pair.option_a },
            ].map(({ opt, other }) => (
              <button
                key={opt.value}
                type="button"
                disabled={loading}
                onClick={() => choose(opt.value, other.value)}
                className="text-left p-4 border border-[var(--pui-border)] bg-[var(--pui-bg)] rounded hover:border-[var(--pui-accent)] transition-colors"
              >
                <div className="font-medium text-sm">{opt.label}</div>
                <pre className="text-xs font-mono text-[var(--pui-text-muted)] mt-2">
                  {JSON.stringify(opt.preview)}
                </pre>
                <div className="mt-3 text-xs font-mono text-[var(--pui-accent)]">Select Preference →</div>
              </button>
            ))}
          </div>
        </div>
      )}

      <div className="border border-[var(--pui-border)] bg-[var(--pui-surface)] rounded p-4">
        <div className="text-xs font-mono text-[var(--pui-text-muted)] mb-3">
          LEARNED PREFERENCES ({prefs.length})
        </div>
        {prefs.length === 0 ? (
          <div className="text-xs text-[var(--pui-text-muted)] py-4">
            Complete a comparison above to start building your Personal Design Profile.
          </div>
        ) : (
          <div className="space-y-2">
            {prefs.map((p) => (
              <div
                key={p.id}
                className="p-3 border border-[var(--pui-border)] bg-[var(--pui-bg)] rounded flex flex-col md:flex-row md:items-center justify-between gap-2"
              >
                <div>
                  <div className="text-xs font-mono">
                    <span className="text-[var(--pui-accent)]">{p.preference_key}</span> ={" "}
                    <span className="font-semibold">{String(p.selected_value?.value ?? p.selected_value)}</span>
                  </div>
                  <div className="text-xs text-[var(--pui-text-muted)] mt-0.5">{p.explanation}</div>
                </div>
                <div className="text-xs font-mono text-[var(--pui-text-muted)] shrink-0">
                  Conf {p.confidence} · BT {p.bt_score} · Obs {p.observation_count}
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
