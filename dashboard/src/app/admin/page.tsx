"use client";

import { useCallback, useEffect, useState } from "react";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Dialog, DialogContent, DialogHeader, DialogTitle, DialogTrigger } from "@/components/ui/dialog";
import { Input } from "@/components/ui/input";

const API = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

type Deal = {
  id: string;
  price: number;
  flex: Record<string, number>;
  status: string;
  created_at: string;
  packages: { name: string; price_min: number; price_max: number; features: Record<string, unknown> };
  leads: { id: string; name: string; phone: string; status: string };
};
type Msg = { role: string; content: string };

export default function AdminPage() {
  const [password, setPassword] = useState("");
  const [authed, setAuthed] = useState(false);
  const [deals, setDeals] = useState<Deal[]>([]);
  const [error, setError] = useState("");
  const [transcript, setTranscript] = useState<Msg[]>([]);
  const [editPrice, setEditPrice] = useState<Record<string, string>>({});

  const load = useCallback(async (pw: string) => {
    const r = await fetch(`${API}/admin/deals`, { headers: { "X-Admin-Password": pw } });
    if (!r.ok) {
      setError("Wrong password");
      setAuthed(false);
      return;
    }
    setError("");
    setAuthed(true);
    sessionStorage.setItem("admin_pw", pw);
    setDeals(await r.json());
  }, []);

  useEffect(() => {
    const saved = sessionStorage.getItem("admin_pw");
    if (saved) {
      setPassword(saved);
      load(saved);
    }
  }, [load]);

  async function act(dealId: string, action: "approve" | "reject") {
    const body =
      action === "approve" && editPrice[dealId]
        ? JSON.stringify({ price: Number(editPrice[dealId]) })
        : JSON.stringify({});
    const r = await fetch(`${API}/admin/deals/${dealId}/${action}`, {
      method: "POST",
      headers: { "Content-Type": "application/json", "X-Admin-Password": password },
      body,
    });
    if (!r.ok) setError(`${action} failed`);
    load(password);
  }

  async function showTranscript(leadId: string) {
    const r = await fetch(`${API}/admin/transcript/${leadId}`, { headers: { "X-Admin-Password": password } });
    setTranscript(r.ok ? (await r.json()).messages : []);
  }

  if (!authed) {
    return (
      <main className="mx-auto max-w-sm p-8">
        <h1 className="pb-4 text-xl font-semibold">Approval dashboard</h1>
        <form
          className="space-y-3"
          onSubmit={(e) => {
            e.preventDefault();
            load(password);
          }}
        >
          <Input
            type="password"
            placeholder="Admin password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
          />
          <Button type="submit" className="w-full">
            Enter
          </Button>
          {error && <p className="text-sm text-red-600">{error}</p>}
        </form>
      </main>
    );
  }

  return (
    <main className="mx-auto max-w-3xl space-y-4 p-4 sm:p-8">
      <div className="flex items-center justify-between">
        <h1 className="text-xl font-semibold">Pending deals</h1>
        <Button variant="outline" onClick={() => load(password)}>
          Refresh
        </Button>
      </div>
      {error && <p className="text-sm text-red-600">{error}</p>}
      {deals.length === 0 && <p className="text-sm text-muted-foreground">Nothing waiting for approval.</p>}
      {deals.map((d) => {
        const hasFlex = d.flex && Object.keys(d.flex).length > 0;
        const outOfBounds = d.price < d.packages.price_min || d.price > d.packages.price_max;
        return (
          <Card key={d.id}>
            <CardHeader>
              <CardTitle className="flex flex-wrap items-center gap-2 text-base">
                {d.leads.name}
                <Badge variant="secondary">{d.packages.name}</Badge>
                <Badge variant={outOfBounds ? "destructive" : "outline"}>₹{d.price}</Badge>
                {hasFlex && <Badge variant="destructive">flex: {JSON.stringify(d.flex)}</Badge>}
                {d.leads.status === "NEEDS_HUMAN" && <Badge variant="destructive">NEEDS_HUMAN</Badge>}
              </CardTitle>
            </CardHeader>
            <CardContent className="space-y-3">
              <p className="text-sm text-muted-foreground">
                Tier range ₹{d.packages.price_min}–₹{d.packages.price_max} · {d.leads.phone} ·{" "}
                {new Date(d.created_at).toLocaleString()}
              </p>
              <div className="flex flex-wrap items-center gap-2">
                <Dialog>
                  <DialogTrigger
                    render={<Button variant="outline" />}
                    onClick={() => showTranscript(d.leads.id)}
                  >
                    Transcript
                  </DialogTrigger>
                  <DialogContent className="max-h-[80vh] overflow-y-auto">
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
                  className="w-28"
                  type="number"
                  placeholder={`₹${d.price}`}
                  value={editPrice[d.id] ?? ""}
                  onChange={(e) => setEditPrice({ ...editPrice, [d.id]: e.target.value })}
                />
                <Button onClick={() => act(d.id, "approve")}>Approve</Button>
                <Button variant="destructive" onClick={() => act(d.id, "reject")}>
                  Reject
                </Button>
              </div>
            </CardContent>
          </Card>
        );
      })}
    </main>
  );
}
