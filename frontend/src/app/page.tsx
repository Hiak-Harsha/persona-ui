"use client";

import { useEffect, useState } from "react";
import { AuthPanel } from "@/components/AuthPanel";
import { IntegrationsSection } from "@/components/IntegrationsSection";
import { OverviewSection } from "@/components/OverviewSection";
import { PreferenceStudioSection } from "@/components/PreferenceStudioSection";
import { ProjectsSection } from "@/components/ProjectsSection";
import { ReferencesSection } from "@/components/ReferencesSection";
import { RemixAndQualitySection } from "@/components/RemixAndQualitySection";
import { apiRequest, getStoredToken, setStoredToken } from "@/lib/api";

const NAV_ITEMS = [
  { id: "overview", num: "01", label: "Overview" },
  { id: "references", num: "02", label: "Reference DNA" },
  { id: "preferences", num: "03", label: "Preference Studio" },
  { id: "projects", num: "04", label: "Projects & Contracts" },
  { id: "remix", num: "05", label: "Remix & Audit" },
  { id: "integrations", num: "06", label: "Integrations" },
];

export default function HomePage() {
  const [authed, setAuthed] = useState(false);
  const [checking, setChecking] = useState(true);
  const [activeTab, setActiveTab] = useState("overview");
  const [userEmail, setUserEmail] = useState("");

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
      <aside className="w-full md:w-64 border-b md:border-b-0 md:border-r border-[var(--pui-border)] bg-[var(--pui-surface)] flex flex-col justify-between shrink-0">
        <div>
          <div className="px-5 py-5 border-b border-[var(--pui-border)]">
            <div className="flex items-center gap-2 text-[11px] font-mono uppercase tracking-[0.16em]">
              <span className="inline-block w-2 h-2 bg-[var(--pui-accent)]" />
              PERSONA UI
            </div>
            <div className="text-[11px] font-mono text-[var(--pui-text-muted)] mt-1.5 truncate">
              {userEmail}
            </div>
          </div>

          <nav className="divide-y divide-[var(--pui-border)] border-b border-[var(--pui-border)]">
            {NAV_ITEMS.map((item) => {
              const active = activeTab === item.id;
              return (
                <button
                  key={item.id}
                  type="button"
                  onClick={() => setActiveTab(item.id)}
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

      <main className="flex-1 min-w-0 p-6 lg:p-10 max-w-6xl">
        {activeTab === "overview" && <OverviewSection onNavigate={setActiveTab} />}
        {activeTab === "references" && <ReferencesSection />}
        {activeTab === "preferences" && <PreferenceStudioSection />}
        {activeTab === "projects" && <ProjectsSection />}
        {activeTab === "remix" && <RemixAndQualitySection />}
        {activeTab === "integrations" && <IntegrationsSection />}
      </main>
    </div>
  );
}
