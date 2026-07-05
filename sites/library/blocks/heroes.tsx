import type { Slots } from "@/types";

export function HeroCentered({ slots }: { slots: Slots }) {
  return (
    <section className="bg-[var(--c-bg)] px-6 py-24 text-center">
      <h1 className="font-[family-name:var(--font-head)] text-4xl font-bold text-[var(--c-primary)] sm:text-6xl">
        {slots.business_name}
      </h1>
      <p className="mx-auto mt-6 max-w-xl text-lg text-[var(--c-fg)]/80">{slots.tagline}</p>
      <a
        href={slots.whatsapp_link}
        className="mt-10 inline-block rounded-full bg-[var(--c-primary)] px-8 py-3 font-semibold text-[var(--c-bg)]"
      >
        Chat on WhatsApp
      </a>
    </section>
  );
}

export function HeroSplit({ slots }: { slots: Slots }) {
  return (
    <section className="grid items-center gap-10 bg-[var(--c-bg)] px-6 py-20 sm:grid-cols-2 sm:px-12">
      <div>
        <h1 className="font-[family-name:var(--font-head)] text-4xl font-bold text-[var(--c-fg)] sm:text-5xl">
          {slots.business_name}
        </h1>
        <p className="mt-4 text-lg text-[var(--c-fg)]/80">{slots.tagline}</p>
        <a
          href={slots.whatsapp_link}
          className="mt-8 inline-block rounded-md bg-[var(--c-primary)] px-6 py-3 font-semibold text-[var(--c-bg)]"
        >
          Reserve a table
        </a>
      </div>
      <div
        aria-hidden
        className="h-64 rounded-xl sm:h-80"
        style={{ background: "linear-gradient(135deg, var(--c-primary), var(--c-accent))" }}
      />
    </section>
  );
}

export function HeroBanner({ slots }: { slots: Slots }) {
  return (
    <section
      className="flex min-h-[70vh] flex-col items-center justify-center px-6 text-center"
      style={{ background: "linear-gradient(160deg, var(--c-surface), var(--c-bg) 60%, var(--c-surface))" }}
    >
      <p className="text-sm uppercase tracking-[0.3em] text-[var(--c-accent)]">Welcome to</p>
      <h1 className="mt-4 font-[family-name:var(--font-head)] text-5xl font-bold text-[var(--c-primary)] sm:text-7xl">
        {slots.business_name}
      </h1>
      <p className="mt-6 max-w-2xl text-lg text-[var(--c-fg)]/80">{slots.tagline}</p>
      <a
        href={slots.whatsapp_link}
        className="mt-10 inline-block border-2 border-[var(--c-primary)] px-10 py-3 font-semibold text-[var(--c-primary)]"
      >
        Enquire now
      </a>
    </section>
  );
}
