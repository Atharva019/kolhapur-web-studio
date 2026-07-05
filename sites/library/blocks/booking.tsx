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
    "mt-1 w-full rounded-md border border-[var(--c-fg)]/20 bg-[var(--c-bg)] px-3 py-2 text-[var(--c-fg)]";

  return (
    <section className="bg-[var(--c-surface)] px-6 py-16 sm:px-12">
      <h2 className="text-center font-[family-name:var(--font-head)] text-3xl font-bold text-[var(--c-fg)]">
        Book Your Stay
      </h2>
      <form className="mx-auto mt-10 max-w-md space-y-4" onSubmit={(e) => e.preventDefault()}>
        <label className="block text-sm font-medium text-[var(--c-fg)]">
          Name
          <input className={field} value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })} />
        </label>
        <label className="block text-sm font-medium text-[var(--c-fg)]">
          Date
          <input type="date" className={field} value={form.date} onChange={(e) => setForm({ ...form, date: e.target.value })} />
        </label>
        <label className="block text-sm font-medium text-[var(--c-fg)]">
          Guests
          <input type="number" min="1" className={field} value={form.guests} onChange={(e) => setForm({ ...form, guests: e.target.value })} />
        </label>
        <a href={href} className="block rounded-md bg-[var(--c-primary)] px-6 py-3 text-center font-semibold text-[var(--c-bg)]">
          Send booking via WhatsApp
        </a>
      </form>
    </section>
  );
}
