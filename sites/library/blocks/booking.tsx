"use client";

import { useState } from "react";
import type { Slots } from "@/types";

// Static export has no backend: the form composes a prefilled WhatsApp message.
export function BookingForm({ slots }: { slots: Slots }) {
  const [form, setForm] = useState({ name: "", date: "", guests: "2" });
  const text = encodeURIComponent(
    `Hi ${slots.business_name}, I'd like to book. Name: ${form.name}, Date: ${form.date}, Guests: ${form.guests}`
  );
  const href = `${slots.whatsapp_link.split("?")[0]}?text=${text}`;

  const field =
    "mt-2 w-full rounded-[var(--radius)] border border-[var(--c-line)] bg-[var(--c-bg)] px-3.5 py-2.5 text-[var(--c-fg)]";
  const label = "block text-xs font-semibold tracking-[0.2em] text-[var(--c-fg)]/70";

  return (
    <section className="bg-[var(--c-surface)] px-6 py-20 sm:px-12">
      <h2 className="text-center font-[family-name:var(--font-head)] text-4xl text-[var(--c-fg)]">Book Your Stay</h2>
      <div aria-hidden className="mx-auto mt-5 h-px w-12 bg-[var(--c-primary)]/50" />
      <form className="mx-auto mt-12 max-w-md space-y-5" onSubmit={(e) => e.preventDefault()}>
        <label className={label}>
          NAME
          <input className={field} value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })} />
        </label>
        <label className={label}>
          DATE
          <input type="date" className={field} value={form.date} onChange={(e) => setForm({ ...form, date: e.target.value })} />
        </label>
        <label className={label}>
          GUESTS
          <input type="number" min="1" className={field} value={form.guests} onChange={(e) => setForm({ ...form, guests: e.target.value })} />
        </label>
        <a
          href={href}
          className="block rounded-[var(--radius)] bg-[var(--c-primary)] px-6 py-3.5 text-center font-semibold text-[var(--c-bg)]"
        >
          Send booking via WhatsApp
        </a>
      </form>
    </section>
  );
}
