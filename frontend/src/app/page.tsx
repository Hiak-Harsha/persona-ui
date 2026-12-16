"use client";

import { useEffect, useState } from "react";
import { AuthPanel } from "@/components/AuthPanel";
import { CommandPalette } from "@/components/CommandPalette";
import { ComponentsSection } from "@/components/ComponentsSection";
import { IntegrationsSection } from "@/components/IntegrationsSection";
import { OverviewSection } from "@/components/OverviewSection";
import { PreferenceStudioSection } from "@/components/PreferenceStudioSection";
import { ProjectsSection } from "@/components/ProjectsSection";
import { ReferencesSection } from "@/components/ReferencesSection";
import { RemixAndQualitySection } from "@/components/RemixAndQualitySection";
import { apiRequest, getStoredToken, setStoredToken } from "@/lib/api";

const NAV_ITEMS = [
  { id: "overview", num: "01", label: "Overview", hint: "Metrics & pipeline" },
  { id: "references", num: "02", label: "Reference DNA", hint: "Search, starters, DNA" },
  { id: "preferences", num: "03", label: "Preference Studio", hint: "Pairwise calibration" },
  { id: "projects", num: "04", label: "Projects & Contracts", hint: "Briefs, overrides, tokens" },
  { id: "remix", num: "05", label: "Remix & Audit", hint: "Conflicts & WCAG check" },
  { id: "components", num: "06", label: "Component Library", hint: "Contracts & code" },
  { id: "integrations", num: "07", label: "Integrations", hint: "API keys, CLI, MCP" },
];

export default function HomePage() {
  const [authed, setAuthed] = useState(false);
  const [checking, setChecking] = useState(true);
  const [activeTab, setActiveTab] = useState("overview");
  const [userEmail, setUserEmail] = useState("");
  const [cmdOpen, setCmdOpen] = useState(false);
  const [mobileNavOpen, setMobileNavOpen] = useState(false);

  function selectTab(id: string) {
    setActiveTab(id);
    if (typeof window !== "undefined" && window.location.hash !== `#${id}`) {
      window.history.pushState(null, "", `#${id}`);
    }
  }

  async function verifySession() {
    const token = getStoredToken();
    if (!token) {
      setAuthed(false);
      setChecking(false);
      return;
    }
    try {
      const me = await apiRequest<{ email: string }>("/auth/me");
      setUserEmail(me.email);
      setAuthed(true);
    } catch {
      setStoredToken(null);
      setAuthed(false);
    } finally {
      setChecking(false);
    }
  }

  useEffect(() => {
    verifySession();
    const syncFromHash = () => {
      const h = window.location.hash.replace(/^#/, "");
      if (NAV_ITEMS.some((item) => item.id === h)) {
        setActiveTab(h);
      }
    };
    syncFromHash();
    window.addEventListener("hashchange", syncFromHash);
    return () => window.removeEventListener("hashchange", syncFromHash);
  }, []);

  useEffect(() => {
    function onKeyDown(e: KeyboardEvent) {
      if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === "k") {
        e.preventDefault();
        setCmdOpen((prev) => !prev);
      } else if (
        !e.metaKey &&
        !e.ctrlKey &&
        !e.altKey &&
        document.activeElement?.tagName !== "INPUT" &&
        document.activeElement?.tagName !== "TEXTAREA" &&
        document.activeElement?.tagName !== "SELECT"
      ) {
        const idx = Number(e.key) - 1;
        if (idx >= 0 && idx < NAV_ITEMS.length) {
          selectTab(NAV_ITEMS[idx].id);
        }
      }
    }
    window.addEventListener("keydown", onKeyDown);
    return () => window.removeEventListener("keydown", onKeyDown);
  }, []);

  if (checking) {
    return (
      <div className="min-h-screen flex items-center justify-center text-xs font-mono text-[var(--pui-text-muted)]">
        LOADING PERSONA UI WORKSPACE...
      </div>
    );
  }

  if (!authed) {
    return <AuthPanel onAuthenticated={verifySession} />;
  }

  return (
    <div className="min-h-screen flex flex-col md:flex-row bg-[var(--pui-bg)]">
      <a
        href="#main-content"
        className="sr-only focus:not-sr-only focus:fixed focus:top-3 focus:left-3 focus:z-50 focus:px-3 focus:py-2 focus:bg-[var(--pui-text)] focus:text-[var(--pui-surface)] focus:text-xs focus:font-mono"
      >
        Skip to main content
      </a>

      <CommandPalette
        open={cmdOpen}
        items={NAV_ITEMS}
        onClose={() => setCmdOpen(false)}
        onSelect={setActiveTab}
      />

      <aside
        aria-label="Workspace navigation"
        className="w-full md:w-64 border-b md:border-b-0 md:border-r border-[var(--pui-border)] bg-[var(--pui-surface)] flex flex-col justify-between shrink-0"
      >
        <div>
          <div className="px-5 py-5 border-b border-[var(--pui-border)]">
            <div className="flex items-center justify-between gap-2">
              <div className="flex items-center gap-2 text-[11px] font-mono uppercase tracking-[0.16em]">
                <span className="inline-block w-2 h-2 bg-[var(--pui-accent)]" />
                PERSONA UI
              </div>
              <div className="flex items-center gap-1.5">
                <button
                  type="button"
                  onClick={() => setCmdOpen(true)}
                  aria-label="Open command palette"
                  className="px-1.5 py-0.5 text-[10px] font-mono border border-[var(--pui-border)] text-[var(--pui-text-muted)] hover:border-[var(--pui-text)]"
                >
                  ⌘K
                </button>
                <button
                  type="button"
                  onClick={() => setMobileNavOpen((v) => !v)}
                  aria-expanded={mobileNavOpen}
                  aria-label="Toggle navigation menu"
                  className="md:hidden px-2 py-0.5 text-[10px] font-mono border border-[var(--pui-border)] text-[var(--pui-text)]"
                >
                  {mobileNavOpen ? "CLOSE" : "MENU"}
                </button>
              </div>
            </div>
            <div className="text-[11px] font-mono text-[var(--pui-text-muted)] mt-1.5 truncate">
              {userEmail}
            </div>
          </div>

          <nav className={`${mobileNavOpen ? "block" : "hidden"} md:block divide-y divide-[var(--pui-border)] border-b border-[var(--pui-border)]`}>
            {NAV_ITEMS.map((item) => {
              const active = activeTab === item.id;
              return (
                <button
                  key={item.id}
                  type="button"
                  aria-current={active ? "page" : undefined}
                  onClick={() => {
                    selectTab(item.id);
                    setMobileNavOpen(false);
                  }}
                  className={`w-full text-left px-5 py-3 text-xs flex items-center gap-3 transition-colors ${
                    active
                      ? "bg-[var(--pui-bg)] text-[var(--pui-text)] font-medium border-l-2 border-l-[var(--pui-accent)]"
                      : "text-[var(--pui-text-muted)] hover:text-[var(--pui-text)] hover:bg-[var(--pui-bg)]/60"
                  }`}
                >
                  <span className={`font-mono text-[10px] ${active ? "text-[var(--pui-accent)]" : ""}`}>
                    {item.num}
                  </span>
                  <span>{item.label}</span>
                </button>
              );
            })}
          </nav>
        </div>

        <div className="p-4 border-t border-[var(--pui-border)]">
          <button
            type="button"
            onClick={() => {
              setStoredToken(null);
              setAuthed(false);
            }}
            className="w-full text-left px-3 py-2 text-[11px] font-mono uppercase tracking-wider text-[var(--pui-text-muted)] hover:text-[var(--pui-danger)] border border-[var(--pui-border)] rounded-[2px]"
          >
            Sign Out
          </button>
        </div>
      </aside>

      <main id="main-content" className="flex-1 min-w-0 p-6 lg:p-10 max-w-6xl">
        {activeTab === "overview" && <OverviewSection onNavigate={selectTab} />}
        {activeTab === "references" && <ReferencesSection />}
        {activeTab === "preferences" && <PreferenceStudioSection />}
        {activeTab === "projects" && <ProjectsSection />}
        {activeTab === "remix" && <RemixAndQualitySection />}
        {activeTab === "components" && <ComponentsSection />}
        {activeTab === "integrations" && <IntegrationsSection />}
      </main>
    </div>
  );
}
