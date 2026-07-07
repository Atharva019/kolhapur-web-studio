"use client";

import { useState } from "react";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Dialog, DialogContent, DialogHeader, DialogTitle, DialogTrigger } from "@/components/ui/dialog";
import { Input } from "@/components/ui/input";
import { api, type Deal, type Msg } from "./api";

export function Approvals({
  deals,
  password,
  busy,
  onAct,
}: {
  deals: Deal[];
  password: string;
  busy: boolean;
  onAct: (dealId: string, action: "approve" | "reject", price?: number) => void;
}) {
  const [transcript, setTranscript] = useState<Msg[]>([]);
  const [editPrice, setEditPrice] = useState<Record<string, string>>({});

  async function showTranscript(leadId: string) {
    const r = await api(`/admin/transcript/${leadId}`, password);
    setTranscript(r.ok ? (await r.json()).messages : []);
  }

  if (deals.length === 0) {
    return (
      <p className="rounded-xl border bg-card p-4 text-sm text-muted-foreground">
        Nothing waiting for approval. Deals appear here when the agent proposes a package.
      </p>
    );
  }

  return (
    <div className="space-y-3">
      {deals.map((d) => {
        const hasFlex = d.flex && Object.keys(d.flex).length > 0;
        const outOfBounds = d.price < d.packages.price_min || d.price > d.packages.price_max;
        return (
          <div key={d.id} className="rounded-xl border bg-card p-4">
            <div className="flex flex-wrap items-center gap-2">
              <p className="min-w-0 flex-1 truncate font-semibold">{d.leads.name}</p>
              <Badge variant="secondary">{d.packages.name}</Badge>
              <Badge variant={outOfBounds ? "destructive" : "outline"} className="tabular-nums">
                ₹{d.price}
              </Badge>
            </div>
            <p className="pt-1 text-xs text-muted-foreground">
              Tier ₹{d.packages.price_min}–₹{d.packages.price_max} · {d.leads.phone} ·{" "}
              {new Date(d.created_at).toLocaleString()}
            </p>
            <div className="flex flex-wrap gap-1.5 pt-1.5">
              {hasFlex && <Badge variant="destructive">flex: {JSON.stringify(d.flex)}</Badge>}
              {d.leads.status === "NEEDS_HUMAN" && <Badge variant="destructive">NEEDS_HUMAN</Badge>}
            </div>

            <div className="flex items-center gap-2 pt-3">
              <Dialog>
                <DialogTrigger
                  render={<Button variant="outline" className="h-11" />}
                  onClick={() => showTranscript(d.leads.id)}
                >
                  Transcript
                </DialogTrigger>
                <DialogContent className="max-h-[85vh] overflow-y-auto">
                  <DialogHeader>
                    <DialogTitle>{d.leads.name}</DialogTitle>
                  </DialogHeader>
                  <div className="space-y-2">
                    {transcript.map((m, i) => (
                      <p key={i} className="text-sm">
                        <span className="font-semibold">{m.role === "user" ? "client" : "agent"}:</span>{" "}
                        <span className="whitespace-pre-wrap">{m.content}</span>
                      </p>
                    ))}
                    {transcript.length === 0 && <p className="text-sm text-muted-foreground">No messages.</p>}
                  </div>
                </DialogContent>
              </Dialog>
              <Input
                className="h-11 flex-1"
                type="number"
                inputMode="numeric"
                placeholder={`₹${d.price}`}
                value={editPrice[d.id] ?? ""}
                onChange={(e) => setEditPrice({ ...editPrice, [d.id]: e.target.value })}
              />
            </div>
            <div className="flex gap-2 pt-2">
              <Button
                className="h-11 flex-1"
                disabled={busy}
                onClick={() => onAct(d.id, "approve", editPrice[d.id] ? Number(editPrice[d.id]) : undefined)}
              >
                Approve
              </Button>
              <Button variant="destructive" className="h-11 flex-1" disabled={busy} onClick={() => onAct(d.id, "reject")}>
                Reject
              </Button>
            </div>
          </div>
        );
      })}
    </div>
  );
}
