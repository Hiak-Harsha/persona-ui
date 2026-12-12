"use client";

import { useEffect, useState } from "react";
import { apiRequest } from "@/lib/api";

interface ApiKeyItem {
  id: string;
  name: string;
  key_prefix: string;
  is_active: boolean;
  raw_key?: string;
}

export function IntegrationsSection() {
  const [keys, setKeys] = useState<ApiKeyItem[]>([]);
  const [keyName, setKeyName] = useState("Coding Agent MCP");
  const [newRawKey, setNewRawKey] = useState<string | null>(null);
  const [consent, setConsent] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    Promise.all([
      apiRequest<ApiKeyItem[]>("/auth/api-keys"),
      apiRequest<{ behavioral_learning_consent: boolean }>("/auth/settings"),
    ])
      .then(([k, s]) => {
        setKeys(k);
        setConsent(s.behavioral_learning_consent);
      })
      .catch((err) => setError(err instanceof Error ? err.message : "Failed to load integrations"));
  }, []);

  async function createKey(e: React.FormEvent) {
    e.preventDefault();
    setError(null);
    try {
      const created = await apiRequest<ApiKeyItem>("/auth/api-keys", {
        method: "POST",
        body: JSON.stringify({ name: keyName }),
      });
      setNewRawKey(created.raw_key || null);
      setKeys((prev) => [created, ...prev]);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to create API key");
    }
  }

  async function toggleConsent(next: boolean) {
    setConsent(next);
    await apiRequest("/auth/settings", {
      method: "PATCH",
      body: JSON.stringify({ behavioral_learning_consent: next }),
    });
  }

  return (
    <div className="space-y-6">
      <div className="border-b border-[var(--pui-border)] pb-3">
        <h2 className="text-lg font-semibold">Developer Integrations & Privacy Controls</h2>
        <p className="text-sm text-[var(--pui-text-muted)]">
          Connect external AI coding agents via REST API, CLI, or MCP server.
        </p>
      </div>

      {error && <div className="p-3 border border-red-800 bg-red-950/30 rounded text-xs text-red-300">{error}</div>}

      <div className="p-4 border border-[var(--pui-border)] bg-[var(--pui-surface)] rounded space-y-3">
        <div className="text-xs font-mono uppercase text-[var(--pui-accent)]">API Keys (X-API-Key)</div>
        <form onSubmit={createKey} className="flex gap-2">
          <input
            type="text"
            required
            value={keyName}
            onChange={(e) => setKeyName(e.target.value)}
            className="flex-1 px-3 py-1.5 text-sm bg-[var(--pui-bg)] border border-[var(--pui-border)] rounded"
          />
          <button
            type="submit"
            className="px-3 py-1.5 text-xs font-medium bg-[var(--pui-accent)] text-[var(--pui-accent-fg)] rounded"
          >
            Generate Key
          </button>
        </form>
        {newRawKey && (
          <div className="p-3 border border-emerald-700 bg-emerald-950/30 rounded text-xs font-mono">
            Copy your key now (shown once): <span className="text-emerald-300">{newRawKey}</span>
          </div>
        )}
        <div className="space-y-1.5">
          {keys.map((k) => (
            <div key={k.id} className="text-xs font-mono flex justify-between p-2 bg-[var(--pui-bg)] border border-[var(--pui-border)] rounded">
              <span>{k.name}</span>
              <span className="text-[var(--pui-text-muted)]">{k.key_prefix}...</span>
            </div>
          ))}
        </div>
      </div>

      <div className="p-4 border border-[var(--pui-border)] bg-[var(--pui-surface)] rounded space-y-2">
        <div className="text-xs font-mono uppercase text-[var(--pui-accent)]">Privacy & Learning Consent</div>
        <label className="flex items-center gap-2 text-sm">
          <input type="checkbox" checked={consent} onChange={(e) => toggleConsent(e.target.checked)} />
          <span>Allow implicit behavioral preference learning from project corrections</span>
        </label>
      </div>
    </div>
  );
}
