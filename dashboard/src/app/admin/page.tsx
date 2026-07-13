"use client";

import { useCallback, useEffect, useState } from "react";
import { CheckCircle2, RefreshCw, Sun, Users } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { api, type Autopilot, type Deal, type LeadRow, type Overview } from "./api";
import { Approvals } from "./approvals";
import { Leads } from "./leads";
import { Today } from "./today";

type Tab = "today" | "leads" | "approvals";

export default function AdminPage() {
  const [password, setPassword] = useState("");
  const [authed, setAuthed] = useState(false);
  const [tab, setTab] = useState<Tab>("today");
  const [overview, setOverview] = useState<Overview | null>(null);
  const [deals, setDeals] = useState<Deal[]>([]);
  const [leads, setLeads] = useState<LeadRow[]>([]);
  const [autopilot, setAutopilot] = useState<Autopilot | null>(null);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  const load = useCallback(async (pw: string) => {
    setBusy(true);
    try {
      const [o, d, l, a] = await Promise.all([
        api("/admin/overview", pw),
        api("/admin/deals", pw),
        api("/admin/leads", pw),
        api("/admin/autopilot", pw),
      ]);
      if (!o.ok || !d.ok || !l.ok || !a.ok) {
        setError(o.status === 401 ? "Wrong password" : "Server error — try refresh");
        if (o.status === 401) setAuthed(false);
        return;
      }
      setError("");
      setAuthed(true);
      localStorage.setItem("admin_pw", pw);
      setOverview(await o.json());
      setDeals(await d.json());
      setLeads(await l.json());
      setAutopilot(await a.json());
    } catch {
      setError("Can't reach the server. It may be waking up — try again in a minute.");
    } finally {
      setBusy(false);
    }
  }, []);

  useEffect(() => {
    const saved = localStorage.getItem("admin_pw");
    if (saved) {
      setPassword(saved);
      load(saved);
    }
  }, [load]);

  // refetch when the operator returns to the tab/app
  useEffect(() => {
    const onVisible = () => {
      if (document.visibilityState === "visible" && authed) load(password);
    };
    document.addEventListener("visibilitychange", onVisible);
    return () => document.removeEventListener("visibilitychange", onVisible);
  }, [authed, password, load]);

  async function transitionLead(leadId: string, to: string) {
    setBusy(true);
    const r = await api(`/admin/leads/${leadId}/transition`, password, {
      method: "POST",
      body: JSON.stringify({ to }),
    });
    if (!r.ok) setError(`Could not update lead (${r.status})`);
    await load(password);
  }

  async function requestPreview(leadId: string) {
    setBusy(true);
    const r = await api(`/admin/leads/${leadId}/preview`, password, { method: "POST" });
    if (!r.ok) setError(`Could not queue preview (${r.status})`);
    await load(password);
  }

  async function buildBatch() {
    setBusy(true);
    const r = await api("/admin/autopilot/tick", password, { method: "POST" });
    if (!r.ok) setError(`Could not queue previews (${r.status})`);
    await load(password);
  }

  async function act(dealId: string, action: "approve" | "reject", price?: number) {
    setBusy(true);
    const r = await api(`/admin/deals/${dealId}/${action}`, password, {
      method: "POST",
      body: JSON.stringify(price !== undefined ? { price } : {}),
    });
    if (!r.ok) setError(`${action} failed`);
    await load(password);
  }

  if (!authed) {
    return (
      <main className="mx-auto flex min-h-dvh w-full max-w-sm flex-col justify-center p-8">
        <div className="flex items-center gap-3 pb-6">
          <span className="flex size-11 items-center justify-center rounded-xl bg-primary text-xl font-extrabold text-primary-foreground">
            क
          </span>
          <div>
            <h1 className="text-lg font-extrabold leading-tight">Kolhapur Web Studio</h1>
            <p className="text-xs text-muted-foreground">operator dashboard</p>
          </div>
        </div>
        <form
          className="space-y-3"
          onSubmit={(e) => {
            e.preventDefault();
            load(password);
          }}
        >
          <Input
            className="h-12"
            type="password"
            placeholder="Admin password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
          />
          <Button type="submit" className="h-12 w-full" disabled={busy}>
            Enter
          </Button>
          {error && <p className="text-sm text-destructive">{error}</p>}
        </form>
      </main>
    );
  }

  const needsCount = overview?.needs_human.length ?? 0;

  return (
    <div className="mx-auto flex min-h-dvh w-full max-w-2xl flex-col">
      <header className="sticky top-0 z-10 flex items-center gap-3 border-b bg-background/90 px-4 py-3 backdrop-blur">
        <span className="flex size-8 items-center justify-center rounded-lg bg-primary text-sm font-extrabold text-primary-foreground">
          क
        </span>
        <h1 className="flex-1 truncate font-extrabold">Kolhapur Web Studio</h1>
        <Button variant="ghost" size="icon" className="size-11" aria-label="Refresh" disabled={busy} onClick={() => load(password)}>
          <RefreshCw className={busy ? "animate-spin" : ""} />
        </Button>
      </header>

      <main className="flex-1 space-y-4 p-4 pb-24">
        {error && <p className="rounded-lg border border-destructive/40 bg-destructive/10 p-3 text-sm text-destructive">{error}</p>}
        {tab === "today" && overview && (
          <Today
            overview={overview}
            autopilot={autopilot}
            busy={busy}
            onTransition={transitionLead}
            onBuildBatch={buildBatch}
            onRequestPreview={requestPreview}
          />
        )}
        {tab === "leads" && (
          <Leads leads={leads} busy={busy} password={password} onTransition={transitionLead} onRefresh={() => load(password)} />
        )}
        {tab === "approvals" && <Approvals deals={deals} password={password} busy={busy} onAct={act} />}
      </main>

      <nav className="fixed inset-x-0 bottom-0 z-10 border-t bg-background/95 backdrop-blur">
        <div className="mx-auto flex max-w-2xl pb-[env(safe-area-inset-bottom)]">
          {(
            [
              { id: "today", label: "Today", icon: Sun, badge: needsCount },
              { id: "leads", label: "Leads", icon: Users, badge: 0 },
              { id: "approvals", label: "Approvals", icon: CheckCircle2, badge: deals.length },
            ] as const
          ).map(({ id, label, icon: Icon, badge }) => (
            <button
              key={id}
              onClick={() => setTab(id)}
              className={`relative flex h-16 flex-1 flex-col items-center justify-center gap-1 text-xs font-semibold ${
                tab === id ? "text-primary" : "text-muted-foreground"
              }`}
            >
              <Icon className="size-5" />
              {label}
              {badge > 0 && (
                <span className="absolute right-[calc(50%-2.2rem)] top-2 flex size-5 items-center justify-center rounded-full bg-primary text-[10px] font-bold text-primary-foreground tabular-nums">
                  {badge}
                </span>
              )}
            </button>
          ))}
        </div>
      </nav>
    </div>
  );
}
