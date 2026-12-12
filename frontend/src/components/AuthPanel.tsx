"use client";

import { useState } from "react";
import { apiRequest, setStoredToken } from "@/lib/api";

interface AuthPanelProps {
  onAuthenticated: () => void;
}

export function AuthPanel({ onAuthenticated }: AuthPanelProps) {
  const [mode, setMode] = useState<"login" | "register">("register");
  const [email, setEmail] = useState("");
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [fullName, setFullName] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    setLoading(true);
    setError(null);
    try {
      const path = mode === "register" ? "/auth/register" : "/auth/login";
      const body =
        mode === "register"
          ? { email, username, password, full_name: fullName }
          : { email, password };
      const res = await apiRequest<{ access_token: string }>(path, {
        method: "POST",
        body: JSON.stringify(body),
      });
      setStoredToken(res.access_token);
      onAuthenticated();
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : "Authentication failed");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="min-h-screen flex items-center justify-center p-6 bg-[var(--pui-bg)]">
      <div className="w-full max-w-md border border-[var(--pui-border)] bg-[var(--pui-surface)] rounded-md p-6">
        <div className="mb-6 border-b border-[var(--pui-border)] pb-4">
          <div className="text-xs font-mono uppercase tracking-widest text-[var(--pui-accent)]">
            PERSONA UI
          </div>
          <h1 className="text-xl font-semibold mt-1">Personal Design Intelligence</h1>
          <p className="text-sm text-[var(--pui-text-muted)] mt-1">
            Learn, remember, and generate project-appropriate UI/UX contracts.
          </p>
        </div>

        <div className="flex gap-2 mb-5">
          <button
            type="button"
            onClick={() => setMode("register")}
            className={`flex-1 py-1.5 text-sm rounded border ${
              mode === "register"
                ? "border-[var(--pui-accent)] text-[var(--pui-accent)] bg-[var(--pui-surface-elevated)]"
                : "border-[var(--pui-border)] text-[var(--pui-text-muted)]"
            }`}
          >
            Create Account
          </button>
          <button
            type="button"
            onClick={() => setMode("login")}
            className={`flex-1 py-1.5 text-sm rounded border ${
              mode === "login"
                ? "border-[var(--pui-accent)] text-[var(--pui-accent)] bg-[var(--pui-surface-elevated)]"
                : "border-[var(--pui-border)] text-[var(--pui-text-muted)]"
            }`}
          >
            Sign In
          </button>
        </div>

        <form onSubmit={handleSubmit} className="space-y-3">
          <div>
            <label className="block text-xs text-[var(--pui-text-muted)] mb-1">Email</label>
            <input
              type="email"
              required
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              placeholder="designer@example.com"
              className="w-full px-3 py-2 text-sm bg-[var(--pui-bg)] border border-[var(--pui-border)] rounded focus:outline-none focus:border-[var(--pui-accent)]"
            />
          </div>

          {mode === "register" && (
            <>
              <div>
                <label className="block text-xs text-[var(--pui-text-muted)] mb-1">Username</label>
                <input
                  type="text"
                  required
                  minLength={3}
                  value={username}
                  onChange={(e) => setUsername(e.target.value)}
                  placeholder="alex_design"
                  className="w-full px-3 py-2 text-sm bg-[var(--pui-bg)] border border-[var(--pui-border)] rounded focus:outline-none focus:border-[var(--pui-accent)]"
                />
              </div>
              <div>
                <label className="block text-xs text-[var(--pui-text-muted)] mb-1">Full Name (optional)</label>
                <input
                  type="text"
                  value={fullName}
                  onChange={(e) => setFullName(e.target.value)}
                  placeholder="Alex Rivera"
                  className="w-full px-3 py-2 text-sm bg-[var(--pui-bg)] border border-[var(--pui-border)] rounded focus:outline-none focus:border-[var(--pui-accent)]"
                />
              </div>
            </>
          )}

          <div>
            <label className="block text-xs text-[var(--pui-text-muted)] mb-1">Password (min 8 chars)</label>
            <input
              type="password"
              required
              minLength={8}
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              className="w-full px-3 py-2 text-sm bg-[var(--pui-bg)] border border-[var(--pui-border)] rounded focus:outline-none focus:border-[var(--pui-accent)]"
            />
          </div>

          {error && (
            <div className="p-2.5 text-xs text-red-300 bg-red-950/50 border border-red-800 rounded">
              {error}
            </div>
          )}

          <button
            type="submit"
            disabled={loading}
            className="w-full py-2 text-sm font-medium bg-[var(--pui-accent)] text-[var(--pui-accent-fg)] rounded hover:opacity-90 disabled:opacity-50"
          >
            {loading ? "Authenticating..." : mode === "register" ? "Create Workspace" : "Sign In"}
          </button>
        </form>
      </div>
    </div>
  );
}
