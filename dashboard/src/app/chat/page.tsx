"use client";

import { Suspense, useRef, useState } from "react";
import { useSearchParams } from "next/navigation";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";

const API = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

type Msg = { role: "user" | "assistant"; content: string };

function Chat() {
  const leadId = useSearchParams().get("lead");
  const [messages, setMessages] = useState<Msg[]>([]);
  const [text, setText] = useState("");
  const [busy, setBusy] = useState(false);
  const bottom = useRef<HTMLDivElement>(null);

  if (!leadId) {
    return <p className="p-8 text-sm text-muted-foreground">Missing lead — open this page from your invite link.</p>;
  }

  async function send() {
    const outgoing = text.trim();
    if (!outgoing || busy) return;
    setText("");
    setMessages((m) => [...m, { role: "user", content: outgoing }]);
    setBusy(true);
    try {
      const r = await fetch(`${API}/chat/${leadId}`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ text: outgoing }),
      });
      const data = await r.json();
      setMessages((m) => [...m, { role: "assistant", content: r.ok ? data.reply : "Something went wrong — try again." }]);
    } catch {
      setMessages((m) => [...m, { role: "assistant", content: "Could not reach the server." }]);
    } finally {
      setBusy(false);
      bottom.current?.scrollIntoView({ behavior: "smooth" });
    }
  }

  return (
    <main className="mx-auto flex h-dvh w-full max-w-lg flex-col p-4">
      <h1 className="pb-3 text-lg font-semibold">Chat with us</h1>
      <div className="flex-1 space-y-3 overflow-y-auto rounded-lg border p-4">
        {messages.length === 0 && (
          <p className="text-sm text-muted-foreground">Say hi — tell us about your business.</p>
        )}
        {messages.map((m, i) => (
          <div key={i} className={m.role === "user" ? "text-right" : "text-left"}>
            <span
              className={`inline-block max-w-[85%] whitespace-pre-wrap rounded-2xl px-4 py-2 text-sm ${
                m.role === "user" ? "bg-primary text-primary-foreground" : "bg-muted"
              }`}
            >
              {m.content}
            </span>
          </div>
        ))}
        {busy && <p className="text-sm text-muted-foreground">typing…</p>}
        <div ref={bottom} />
      </div>
      <form
        className="flex gap-2 pt-3"
        onSubmit={(e) => {
          e.preventDefault();
          send();
        }}
      >
        <Input value={text} onChange={(e) => setText(e.target.value)} placeholder="Type a message" disabled={busy} />
        <Button type="submit" disabled={busy || !text.trim()}>
          Send
        </Button>
      </form>
    </main>
  );
}

// useSearchParams needs a Suspense boundary under static export
export default function ChatPage() {
  return (
    <Suspense>
      <Chat />
    </Suspense>
  );
}
