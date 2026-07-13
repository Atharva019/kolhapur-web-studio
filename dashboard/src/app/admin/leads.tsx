"use client";

import { useState } from "react";
import { ExternalLink, MessageCircle } from "lucide-react";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { api, type LeadRow, waLink } from "./api";

const CHIPS: Record<string, string[] | null> = {
  Contacted: ["CONTACTED"],
  Talking: ["REPLIED", "QUALIFYING", "GATHERING_REQUIREMENTS", "BUDGET_DISCOVERY", "PACKAGE_PROPOSED", "NEGOTIATING", "PENDING_APPROVAL"],
  Paid: ["APPROVED", "PAYMENT_SENT", "PAID", "IN_PRODUCTION", "REVIEW"],
  Delivered: ["DELIVERED", "CLOSED"],
  All: null,
};

// operator-meaningful steps only; mid-pipeline is agent/factory-driven
const NEXT: Record<string, [string, string]> = {
  CONTACTED: ["REPLIED", "They replied"],
  REVIEW: ["DELIVERED", "Client approved"],
  DELIVERED: ["CLOSED", "Close"],
};

export function PreviewCell({
  preview: p,
  busy,
  onRequest,
}: {
  preview: LeadRow["preview"];
  busy: boolean;
  onRequest: () => void;
}) {
  if (p?.status === "deployed" && p.url) {
    return (
      <Button
        variant="outline"
        nativeButton={false}
        className="h-11 flex-1"
        render={<a href={p.url} target="_blank" rel="noreferrer" />}
      >
        Preview <ExternalLink className="size-3.5" />
      </Button>
    );
  }
  if (p?.status === "pending")
    return <span className="flex-1 text-center text-xs text-muted-foreground">Queued — worker will build it</span>;
  if (p?.status === "building")
    return <span className="flex-1 text-center text-xs text-muted-foreground">Building…</span>;
  return (
    <Button variant="outline" className="h-11 flex-1" disabled={busy} onClick={onRequest}>
      {p?.status === "failed" ? "Failed — retry" : "Make preview"}
    </Button>
  );
}

export function Leads({
  leads,
  busy,
  password,
  onTransition,
  onRefresh,
}: {
  leads: LeadRow[];
  busy: boolean;
  password: string;
  onTransition: (leadId: string, to: string) => void;
  onRefresh: () => void;
}) {
  const [chip, setChip] = useState<string>("All");
  const statuses = CHIPS[chip];
  const shown = statuses ? leads.filter((l) => statuses.includes(l.status)) : leads;

  async function requestPreview(leadId: string) {
    await api(`/admin/leads/${leadId}/preview`, password, { method: "POST" });
    onRefresh();
  }

  return (
    <div className="space-y-3">
      <div className="-mx-4 flex gap-2 overflow-x-auto px-4 pb-1">
        {Object.entries(CHIPS).map(([name, sts]) => {
          const count = sts ? leads.filter((l) => sts.includes(l.status)).length : leads.length;
          return (
            <button
              key={name}
              onClick={() => setChip(name)}
              className={`shrink-0 rounded-full border px-3.5 py-2 text-xs font-semibold tabular-nums transition-colors ${
                chip === name ? "border-primary bg-primary text-primary-foreground" : "bg-card text-muted-foreground"
              }`}
            >
              {name} {count}
            </button>
          );
        })}
      </div>

      {shown.length === 0 && (
        <p className="rounded-xl border bg-card p-4 text-sm text-muted-foreground">
          No leads here yet — they appear once outreach moves them past COLD.
        </p>
      )}

      {shown.map((l) => (
        <div key={l.id} className="rounded-xl border bg-card p-3">
          <div className="flex items-center gap-2">
            <p className="min-w-0 flex-1 truncate font-semibold">{l.name}</p>
            {l.score != null && <Badge variant="secondary" className="shrink-0 tabular-nums">{l.score}</Badge>}
            <Badge variant="outline" className="shrink-0">{l.status.toLowerCase().replace(/_/g, " ")}</Badge>
          </div>
          <p className="pt-0.5 text-xs text-muted-foreground">
            {[l.category, l.phone ?? "no phone"].filter(Boolean).join(" · ")}
          </p>
          {l.deal && (
            <div className="flex flex-wrap gap-1.5 pt-1.5">
              <Badge variant="secondary" className="tabular-nums">₹{l.deal.price}</Badge>
              <Badge variant={l.deal.payment_status === "paid" ? "default" : "outline"}>
                {l.deal.payment_status ? `payment ${l.deal.payment_status}` : `deal ${l.deal.status}`}
              </Badge>
            </div>
          )}
          <div className="flex items-center gap-2 pt-2.5">
            <PreviewCell preview={l.preview} busy={busy} onRequest={() => requestPreview(l.id)} />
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
            {NEXT[l.status] && (
              <Button className="h-11 flex-1" disabled={busy} onClick={() => onTransition(l.id, NEXT[l.status][0])}>
                {NEXT[l.status][1]}
              </Button>
            )}
          </div>
        </div>
      ))}
    </div>
  );
}
