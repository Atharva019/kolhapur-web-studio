"use client";

import { MessageCircle } from "lucide-react";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { type Autopilot, type Overview, waLink, waOutreachLink } from "./api";
import { PreviewCell } from "./leads";

const STAGES = ["contacted", "replied", "conversing", "proposed", "approved", "paid"] as const;

function FunnelLadder({ funnel }: { funnel: Record<string, number> }) {
  const max = Math.max(1, ...STAGES.map((s) => funnel[s] ?? 0));
  return (
    <section className="rounded-xl border bg-card p-4">
      <h2 className="pb-3 text-xs font-bold uppercase tracking-widest text-muted-foreground">Pipeline</h2>
      <div className="space-y-2">
        {STAGES.map((stage, i) => {
          const count = funnel[stage] ?? 0;
          return (
            <div key={stage} className="flex items-center gap-3">
              <span className="w-24 shrink-0 text-xs capitalize text-muted-foreground">{stage}</span>
              <div className="h-2.5 flex-1 overflow-hidden rounded-full bg-muted">
                <div
                  className="h-full rounded-full bg-primary transition-[width] duration-500"
                  style={{ width: `${(count / max) * 100}%`, opacity: 0.45 + (i / (STAGES.length - 1)) * 0.55 }}
                />
              </div>
              <span className="w-8 shrink-0 text-right text-sm font-bold tabular-nums">{count}</span>
            </div>
          );
        })}
      </div>
    </section>
  );
}

function AutopilotCard({ ap, busy, onBuild }: { ap: Autopilot; busy: boolean; onBuild: () => void }) {
  const done = ap.built_today >= ap.target;
  const canBuild = ap.remaining_cold > 0 && !done;
  return (
    <section className="rounded-xl border bg-card p-4">
      <div className="flex items-center justify-between pb-2">
        <h2 className="text-xs font-bold uppercase tracking-widest text-muted-foreground">Preview autopilot</h2>
        <span className="text-sm font-bold tabular-nums">
          {ap.built_today}/{ap.target} today
        </span>
      </div>
      <div className="h-2.5 overflow-hidden rounded-full bg-muted">
        <div
          className="h-full rounded-full bg-primary transition-[width] duration-500"
          style={{ width: `${Math.min(100, (ap.built_today / Math.max(1, ap.target)) * 100)}%` }}
        />
      </div>
      <p className="pt-2 text-xs text-muted-foreground">
        {ap.ready} ready to send · {ap.building} building · {ap.remaining_cold} cold without preview
      </p>
      <p className="pt-1 text-xs text-muted-foreground/70">
        Builds run on your machine — keep the worker running (backend: python -m src.worker)
      </p>
      <Button variant="outline" className="mt-2.5 h-11 w-full" disabled={busy || !canBuild} onClick={onBuild}>
        {ap.remaining_cold === 0
          ? "No cold leads left — import more"
          : done
            ? "Daily target reached"
            : `Build next ${Math.min(ap.batch, ap.remaining_cold)} now`}
      </Button>
    </section>
  );
}

export function Today({
  overview,
  autopilot,
  busy,
  onTransition,
  onBuildBatch,
  onRequestPreview,
}: {
  overview: Overview;
  autopilot: Autopilot | null;
  busy: boolean;
  onTransition: (leadId: string, to: string) => void;
  onBuildBatch: () => void;
  onRequestPreview: (leadId: string) => void;
}) {
  const { funnel, escaped, needs_human, queue, total } = overview;
  return (
    <div className="space-y-4">
      <FunnelLadder funnel={funnel} />
      {autopilot && <AutopilotCard ap={autopilot} busy={busy} onBuild={onBuildBatch} />}
      <p className="px-1 text-xs text-muted-foreground">
        {total} leads
        {Object.entries(escaped).map(([k, v]) => ` · ${k.toLowerCase().replace("_", " ")}: ${v}`)}
      </p>

      {needs_human.length > 0 && (
        <section className="space-y-2">
          <h2 className="px-1 text-xs font-bold uppercase tracking-widest text-destructive">Needs you</h2>
          {needs_human.map((l) => (
            <div key={l.id} className="flex items-center gap-3 rounded-xl border border-l-4 border-l-destructive bg-card p-3">
              <div className="min-w-0 flex-1">
                <p className="truncate font-semibold">{l.name}</p>
                <p className="text-xs text-muted-foreground">{l.phone ?? "no phone"}</p>
              </div>
              {waLink(l.phone) && (
                <Button
                  variant="outline"
                  size="icon"
                  nativeButton={false}
                  className="size-11"
                  render={<a href={waLink(l.phone)!} target="_blank" rel="noreferrer" aria-label="Open WhatsApp" />}
                >
                  <MessageCircle />
                </Button>
              )}
              <Button className="h-11" disabled={busy} onClick={() => onTransition(l.id, "REPLIED")}>
                Resume
              </Button>
            </div>
          ))}
        </section>
      )}

      <section className="space-y-2">
        <h2 className="px-1 text-xs font-bold uppercase tracking-widest text-muted-foreground">
          Outreach queue · top cold leads
        </h2>
        {queue.length === 0 && (
          <p className="rounded-xl border bg-card p-4 text-sm text-muted-foreground">
            No cold leads left — import more or enjoy the day.
          </p>
        )}
        {queue.map((l) => (
          <div key={l.id} className="rounded-xl border bg-card p-3">
            <div className="flex items-center gap-2">
              <p className="min-w-0 flex-1 truncate font-semibold">{l.name}</p>
              <Badge variant="secondary" className="shrink-0 tabular-nums">{l.score}</Badge>
            </div>
            <p className="pt-0.5 text-xs text-muted-foreground">
              {[l.category, l.phone ?? "no phone"].filter(Boolean).join(" · ")}
            </p>
            <div className="flex items-center gap-2 pt-2.5">
              <PreviewCell
                preview={l.preview_status ? { status: l.preview_status, url: l.preview_url ?? null } : null}
                busy={busy}
                onRequest={() => onRequestPreview(l.id)}
              />
              {waOutreachLink(l) && (
                <Button
                  variant={l.preview_url ? "default" : "outline"}
                  size="icon"
                  nativeButton={false}
                  className="size-11"
                  render={
                    <a
                      href={waOutreachLink(l)!}
                      target="_blank"
                      rel="noreferrer"
                      aria-label={l.preview_url ? "WhatsApp with first-touch message loaded" : "Open WhatsApp"}
                    />
                  }
                >
                  <MessageCircle />
                </Button>
              )}
              <Button className="h-11 flex-1" disabled={busy} onClick={() => onTransition(l.id, "CONTACTED")}>
                Mark contacted
              </Button>
            </div>
          </div>
        ))}
      </section>
    </div>
  );
}
