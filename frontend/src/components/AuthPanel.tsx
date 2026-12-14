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

  async function handleGuestDemo() {
    setLoading(true);
    setError(null);
    try {
      const res = await apiRequest<{ access_token: string }>("/auth/demo-guest", { method: "POST" });
      setStoredToken(res.access_token);
      onAuthenticated();
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : "Guest sandbox unavailable");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="min-h-screen grid lg:grid-cols-12 bg-[var(--pui-bg)]">
      {/* Left architectural manifesto */}
      <div className="lg:col-span-7 border-b lg:border-b-0 lg:border-r border-[var(--pui-border)] p-8 lg:p-14 flex flex-col justify-between">
        <div>
          <div className="flex items-center gap-3 text-[11px] font-mono uppercase tracking-[0.18em] text-[var(--pui-text-muted)]">
            <span className="inline-block w-2 h-2 bg-[var(--pui-accent)]" />
            PERSONA UI · SPEC 1.0
          </div>
          <h1 className="font-display text-5xl lg:text-6xl leading-[1.04] tracking-tight mt-8 max-w-xl">
            Every application should feel intentionally designed for its user.
          </h1>
          <p className="text-sm text-[var(--pui-text-muted)] mt-5 max-w-lg leading-relaxed">
            A persistent design intelligence engine that separates your personal visual &amp; UX preferences from
            project-specific context—producing portable Personal Design Contracts instead of generic templates.
          </p>
        </div>

        <div className="grid sm:grid-cols-3 border-t border-[var(--pui-border)] pt-6 mt-12 gap-6">
          <div>
            <div className="text-[10px] font-mono text-[var(--pui-accent)]">01 · LEARN</div>
            <div className="text-xs font-medium mt-1">Bradley-Terry Studio</div>
            <p className="text-xs text-[var(--pui-text-muted)] mt-1">
              Calibrate isolated visual &amp; UX dimensions with explainable confidence.
            </p>
          </div>
          <div>
            <div className="text-[10px] font-mono text-[var(--pui-accent)]">02 · SEPARATE</div>
            <div className="text-xs font-medium mt-1">4-Level Inheritance</div>
            <p className="text-xs text-[var(--pui-text-muted)] mt-1">
              Project overrides never silently corrupt your global design identity.
            </p>
          </div>
          <div>
            <div className="text-[10px] font-mono text-[var(--pui-accent)]">03 · SHIP</div>
            <div className="text-xs font-medium mt-1">Design Contracts</div>
            <p className="text-xs text-[var(--pui-text-muted)] mt-1">
              Consume tokens, CSS, and UX rules via REST, CLI, or MCP agents.
            </p>
          </div>
        </div>
      </div>

      {/* Right auth form */}
      <div className="lg:col-span-5 bg-[var(--pui-surface)] p-8 lg:p-14 flex items-center justify-center">
        <div className="w-full max-w-sm">
          <div className="flex border-b border-[var(--pui-border)] mb-6">
            <button
              type="button"
              onClick={() => setMode("register")}
              className={`pb-2.5 pr-5 text-xs font-mono uppercase tracking-wider border-b-2 transition-colors ${
                mode === "register"
                  ? "border-[var(--pui-accent)] text-[var(--pui-text)]"
                  : "border-transparent text-[var(--pui-text-muted)]"
              }`}
            >
              Create Workspace
            </button>
            <button
              type="button"
              onClick={() => setMode("login")}
              className={`pb-2.5 px-5 text-xs font-mono uppercase tracking-wider border-b-2 transition-colors ${
                mode === "login"
                  ? "border-[var(--pui-accent)] text-[var(--pui-text)]"
                  : "border-transparent text-[var(--pui-text-muted)]"
              }`}
            >
              Sign In
            </button>
          </div>

          <form onSubmit={handleSubmit} className="space-y-4">
            <div>
              <label className="block text-[11px] font-mono uppercase text-[var(--pui-text-muted)] mb-1">
                Email
              </label>
              <input
                type="email"
                required
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                placeholder="designer@studio.dev"
                className="w-full px-3 py-2 text-sm bg-[var(--pui-bg)] border border-[var(--pui-border)] rounded-[2px] focus:outline-none focus:border-[var(--pui-text)]"
              />
            </div>

            {mode === "register" && (
              <>
                <div>
                  <label className="block text-[11px] font-mono uppercase text-[var(--pui-text-muted)] mb-1">
                    Username
                  </label>
                  <input
                    type="text"
                    required
                    minLength={3}
                    value={username}
                    onChange={(e) => setUsername(e.target.value)}
                    placeholder="alex_design"
                    className="w-full px-3 py-2 text-sm bg-[var(--pui-bg)] border border-[var(--pui-border)] rounded-[2px] focus:outline-none focus:border-[var(--pui-text)]"
                  />
                </div>
                <div>
                  <label className="block text-[11px] font-mono uppercase text-[var(--pui-text-muted)] mb-1">
                    Full Name
                  </label>
                  <input
                    type="text"
                    value={fullName}
                    onChange={(e) => setFullName(e.target.value)}
                    placeholder="Alex Rivera"
                    className="w-full px-3 py-2 text-sm bg-[var(--pui-bg)] border border-[var(--pui-border)] rounded-[2px] focus:outline-none focus:border-[var(--pui-text)]"
                  />
                </div>
              </>
            )}

            <div>
              <label className="block text-[11px] font-mono uppercase text-[var(--pui-text-muted)] mb-1">
                Password
              </label>
              <input
                type="password"
                required
                minLength={8}
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                placeholder="Minimum 8 characters"
                className="w-full px-3 py-2 text-sm bg-[var(--pui-bg)] border border-[var(--pui-border)] rounded-[2px] focus:outline-none focus:border-[var(--pui-text)]"
              />
            </div>

            {error && (
              <div className="p-2.5 text-xs text-[var(--pui-danger)] bg-red-50 border border-red-200 rounded-[2px]">
                {error}
              </div>
            )}

            <button
              type="submit"
              disabled={loading}
              className="w-full py-2.5 text-xs font-mono uppercase tracking-wider bg-[var(--pui-text)] text-[var(--pui-surface)] rounded-[2px] hover:bg-[var(--pui-accent)] transition-colors disabled:opacity-50"
            >
              {loading ? "Authenticating..." : mode === "register" ? "Initialize Workspace →" : "Enter Workspace →"}
            </button>

            <div className="pt-3 border-t border-[var(--pui-border)]">
              <button
                type="button"
                disabled={loading}
                onClick={handleGuestDemo}
                className="w-full py-2 text-[11px] font-mono uppercase tracking-wider border border-[var(--pui-border)] text-[var(--pui-text)] rounded-[2px] hover:border-[var(--pui-accent)] hover:text-[var(--pui-accent)] transition-colors disabled:opacity-50"
              >
                Try Isolated Guest Sandbox (No Signup)
              </button>
            </div>
          </form>
        </div>
      </div>
    </div>
  );
}
