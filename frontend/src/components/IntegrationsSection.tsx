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

interface AgentBundle {
  api_url: string;
  mcp_server_entry: Record<string, unknown>;
  cli_setup_command: string;
  skill_markdown: string;
}

export function IntegrationsSection() {
  const [keys, setKeys] = useState<ApiKeyItem[]>([]);
  const [keyName, setKeyName] = useState("Coding Agent MCP");
  const [newRawKey, setNewRawKey] = useState<string | null>(null);
  const [bundle, setBundle] = useState<AgentBundle | null>(null);
  const [targetClient, setTargetClient] = useState<"antigravity" | "claude" | "cursor" | "all">("all");
  const [copied, setCopied] = useState(false);
  const [consent, setConsent] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    Promise.all([
      apiRequest<ApiKeyItem[]>("/auth/api-keys"),
      apiRequest<{ behavioral_learning_consent: boolean }>("/auth/settings"),
      apiRequest<AgentBundle>("/integrations/agent-bundle"),
    ])
      .then(([k, s, b]) => {
        setKeys(k);
        setConsent(s.behavioral_learning_consent);
        setBundle(b);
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
    const prev = consent;
    setConsent(next);
    setError(null);
    try {
      await apiRequest("/auth/settings", {
        method: "PATCH",
        body: JSON.stringify({ behavioral_learning_consent: next }),
      });
    } catch (err) {
      setConsent(prev);
      setError(err instanceof Error ? err.message : "Failed to update consent setting");
    }
  }

  const setupCommand = bundle
    ? `${bundle.cli_setup_command.replace("<YOUR_PUI_API_KEY>", newRawKey || "<YOUR_PUI_API_KEY>")} --target ${targetClient}`
    : "";

  async function copyCommand() {
    if (!setupCommand) return;
    await navigator.clipboard.writeText(setupCommand);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  }

  return (
    <div className="space-y-6">
      <header className="border-b border-[var(--pui-border)] pb-4">
        <div className="text-[10px] font-mono uppercase tracking-[0.18em] text-[var(--pui-accent)]">
          07 · AGENT ECOSYSTEM &amp; PRIVACY
        </div>
        <h1 className="font-display text-4xl mt-1">Integrations &amp; Governance</h1>
      </header>

      {error && <div className="p-3 border border-red-200 bg-red-50 text-xs text-[var(--pui-danger)]">{error}</div>}

      <div className="border border-[var(--pui-border)] bg-[var(--pui-surface)] p-6 space-y-4">
        <div className="text-[11px] font-mono uppercase text-[var(--pui-accent)]">1 · Generate API Key (X-API-Key)</div>
        <form onSubmit={createKey} className="flex gap-2">
          <input
            type="text"
            required
            value={keyName}
            onChange={(e) => setKeyName(e.target.value)}
            className="flex-1 px-3 py-1.5 text-xs bg-[var(--pui-bg)] border border-[var(--pui-border)] rounded-[2px]"
          />
          <button
            type="submit"
            className="px-4 py-1.5 text-[11px] font-mono uppercase tracking-wider bg-[var(--pui-text)] text-[var(--pui-surface)] rounded-[2px]"
          >
            Generate Key
          </button>
        </form>
        {newRawKey && (
          <div className="p-3 border border-emerald-300 bg-emerald-50 text-xs font-mono">
            Copy once: <span className="font-semibold">{newRawKey}</span>
          </div>
        )}
        <div className="divide-y divide-[var(--pui-border)] border border-[var(--pui-border)]">
          {keys.length === 0 ? (
            <div className="p-3 text-xs text-[var(--pui-text-muted)]">No API keys created yet.</div>
          ) : (
            keys.map((k) => (
              <div key={k.id} className="text-xs font-mono flex justify-between p-3 bg-[var(--pui-bg)]">
                <span>{k.name}</span>
                <span className="text-[var(--pui-text-muted)]">{k.key_prefix}...</span>
              </div>
            ))
          )}
        </div>
      </div>

      {bundle && (
        <div className="border border-[var(--pui-border)] bg-[var(--pui-surface)] p-6 space-y-4">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <div className="text-[11px] font-mono uppercase text-[var(--pui-accent)]">
              2 · Connect AI Coding Agent CLI (Any User)
            </div>
            <div className="flex items-center gap-2">
              <select
                value={targetClient}
                onChange={(e) => setTargetClient(e.target.value as "antigravity" | "claude" | "cursor" | "all")}
                aria-label="Target AI coding agent"
                className="px-2 py-1 text-[11px] font-mono bg-[var(--pui-bg)] border border-[var(--pui-border)]"
              >
                <option value="all">All (Antigravity + Claude + Cursor)</option>
                <option value="antigravity">Antigravity CLI</option>
                <option value="claude">Claude Code</option>
                <option value="cursor">Cursor</option>
              </select>
              <button
                type="button"
                onClick={copyCommand}
                className="px-3 py-1 text-[11px] font-mono border border-[var(--pui-border)] hover:border-[var(--pui-text)]"
              >
                {copied ? "Copied" : "Copy Command"}
              </button>
            </div>
          </div>
          <p className="text-xs text-[var(--pui-text-muted)]">
            Run this once in your terminal to register the <code className="font-mono">persona-ui</code> MCP server and
            global <code className="font-mono">SKILL.md</code> so your coding agent asks about your design preferences
            before building any UI:
          </p>
          <pre className="text-xs font-mono p-3 bg-[var(--pui-bg)] border border-[var(--pui-border)] overflow-x-auto">
            {setupCommand}
          </pre>
          <details className="text-xs">
            <summary className="cursor-pointer font-mono text-[11px] text-[var(--pui-text-muted)]">
              Or paste raw mcp_config.json snippet manually
            </summary>
            <pre className="mt-2 text-xs font-mono p-3 bg-[var(--pui-bg)] border border-[var(--pui-border)] overflow-x-auto">
              {JSON.stringify(bundle.mcp_server_entry, null, 2)}
            </pre>
          </details>
        </div>
      )}

      <div className="border border-[var(--pui-border)] bg-[var(--pui-surface)] p-6 space-y-2">
        <div className="text-[11px] font-mono uppercase text-[var(--pui-accent)]">Privacy &amp; Learning Consent</div>
        <label className="flex items-center gap-2 text-xs">
          <input type="checkbox" checked={consent} onChange={(e) => toggleConsent(e.target.checked)} />
          <span>Allow implicit behavioral preference learning from project corrections</span>
        </label>
      </div>
    </div>
  );
}
