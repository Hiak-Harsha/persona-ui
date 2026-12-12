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
  { id: "overview", label: "Overview" },
  { id: "references", label: "Reference Library & DNA" },
  { id: "preferences", label: "Preference Studio" },
  { id: "projects", label: "Projects & Contracts" },
  { id: "remix", label: "Remix & Quality Audit" },
  { id: "integrations", label: "Integrations & Privacy" },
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
        Initializing PERSONA UI workspace...
      </div>
    );
  }

  if (!authed) {
    return <AuthPanel onAuthenticated={verifySession} />;
  }

  return (
    <div className="min-h-screen flex flex-col md:flex-row bg-[var(--pui-bg)]">
      <aside className="w-full md:w-60 border-b md:border-b-0 md:border-r border-[var(--pui-border)] bg-[var(--pui-surface)] p-4 flex flex-col justify-between shrink-0">
        <div>
          <div className="pb-4 mb-4 border-b border-[var(--pui-border)]">
            <div className="text-xs font-mono uppercase tracking-widest text-[var(--pui-accent)]">
              PERSONA UI
            </div>
            <div className="text-xs text-[var(--pui-text-muted)] mt-1 truncate">{userEmail}</div>
          </div>
          <nav className="space-y-1">
            {NAV_ITEMS.map((item) => (
              <button
                key={item.id}
                type="button"
                onClick={() => setActiveTab(item.id)}
                className={`w-full text-left px-3 py-2 text-xs rounded transition-colors ${
                  activeTab === item.id
                    ? "bg-[var(--pui-surface-elevated)] text-[var(--pui-accent)] border border-[var(--pui-border)] font-medium"
                    : "text-[var(--pui-text-muted)] hover:text-[var(--pui-text)]"
                }`}
              >
                {item.label}
              </button>
            ))}
          </nav>
        </div>

        <button
          type="button"
          onClick={() => {
            setStoredToken(null);
            setAuthed(false);
          }}
          className="mt-6 w-full text-left px-3 py-1.5 text-xs text-[var(--pui-text-muted)] hover:text-red-300 border border-[var(--pui-border)] rounded"
        >
          Sign Out
        </button>
      </aside>

      <main className="flex-1 p-6 max-w-6xl">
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
