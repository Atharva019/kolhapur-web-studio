import type { Slots } from "@/types";

function area(slots: Slots): string {
  // "Panhala Fort Road, Kolhapur" -> "PANHALA FORT ROAD · KOLHAPUR"
  return slots.address.split(",").slice(0, 2).join(" · ").toUpperCase();
}

export function HeroCentered({ slots }: { slots: Slots }) {
  return (
    <section className="rise bg-[var(--c-bg)] px-6 pb-20 pt-24 text-center sm:pt-32">
      <p className="text-xs font-semibold tracking-[0.35em] text-[var(--c-accent)]">{area(slots)}</p>
      <h1 className="mx-auto mt-6 max-w-3xl font-[family-name:var(--font-head)] text-[clamp(2.8rem,9vw,5.5rem)] leading-[1.05] text-[var(--c-fg)]">
        {slots.business_name}
      </h1>
      <p className="mx-auto mt-6 max-w-md text-lg leading-relaxed text-[var(--c-fg)]/75">{slots.tagline}</p>
      <div className="mt-10 flex flex-wrap items-center justify-center gap-4">
        <a
          href={slots.whatsapp_link}
          className="rounded-[var(--radius)] bg-[var(--c-primary)] px-7 py-3 font-semibold text-[var(--c-bg)]"
        >
          Chat on WhatsApp
        </a>
        <a href={`tel:${slots.phone}`} className="font-semibold text-[var(--c-primary)] underline underline-offset-4">
          {slots.phone}
        </a>
      </div>
    </section>
  );
}

export function HeroSplit({ slots }: { slots: Slots }) {
  const monogram = slots.business_name.trim().charAt(0);
  return (
    <section className="grid items-stretch bg-[var(--c-bg)] sm:grid-cols-2">
      <div className="rise flex flex-col justify-center px-6 py-20 sm:px-12 sm:py-28">
        <p className="text-xs font-semibold tracking-[0.35em] text-[var(--c-accent)]">{area(slots)}</p>
        <h1 className="mt-6 font-[family-name:var(--font-head)] text-[clamp(2.6rem,6vw,4.5rem)] leading-[1.08] text-[var(--c-fg)]">
          {slots.business_name}
        </h1>
        <p className="mt-5 max-w-md text-lg leading-relaxed text-[var(--c-fg)]/75">{slots.tagline}</p>
        <div className="mt-9">
          <a
            href={slots.whatsapp_link}
            className="inline-block rounded-[var(--radius)] bg-[var(--c-primary)] px-7 py-3 font-semibold text-[var(--c-bg)]"
          >
            Reserve a table
          </a>
        </div>
      </div>
      {/* Typographic monogram in place of a stock photo: specific to the brand, never generic */}
      <div className="relative flex min-h-72 items-center justify-center overflow-hidden bg-[var(--c-primary)]">
        <span
          aria-hidden
          className="select-none font-[family-name:var(--font-head)] text-[min(38vw,22rem)] leading-none text-[var(--c-bg)]/15"
        >
          {monogram}
        </span>
        <span className="absolute bottom-6 text-xs font-semibold tracking-[0.35em] text-[var(--c-bg)]/70">
          EST. KOLHAPUR
        </span>
      </div>
    </section>
  );
}

export function HeroBanner({ slots }: { slots: Slots }) {
  return (
    <section className="rise flex min-h-[78vh] flex-col items-center justify-center bg-[var(--c-bg)] px-6 text-center">
      <p className="text-xs font-semibold tracking-[0.45em] text-[var(--c-primary)]">{area(slots)}</p>
      <div aria-hidden className="mt-8 h-px w-16 bg-[var(--c-primary)]/60" />
      <h1 className="mt-8 max-w-4xl font-[family-name:var(--font-head)] text-[clamp(3rem,10vw,6.5rem)] leading-[1.02] text-[var(--c-fg)]">
        {slots.business_name}
      </h1>
      <p className="mt-6 max-w-xl font-[family-name:var(--font-head)] text-xl italic leading-relaxed text-[var(--c-fg)]/70">
        {slots.tagline}
      </p>
      <a
        href={slots.whatsapp_link}
        className="mt-12 inline-block rounded-[var(--radius)] border border-[var(--c-primary)] px-10 py-3.5 text-sm font-semibold tracking-[0.15em] text-[var(--c-primary)]"
      >
        ENQUIRE ON WHATSAPP
      </a>
    </section>
  );
}

// Premium tier: full-viewport hero inside a thin brass "durbar frame" — the
// signature of the heirloom look. Royal-invitation register, not a web banner.
export function HeroPremium({ slots }: { slots: Slots }) {
  return (
    <section className="relative flex min-h-svh flex-col items-center justify-center bg-[var(--c-bg)] px-6 text-center">
      <div aria-hidden className="pointer-events-none absolute inset-3 border border-[var(--c-primary)]/40 sm:inset-5" />
      <div aria-hidden className="pointer-events-none absolute inset-5 border border-[var(--c-primary)]/20 sm:inset-7" />
      <div className="rise flex flex-col items-center">
        <p className="text-xs font-semibold tracking-[0.5em] text-[var(--c-primary)]">{area(slots)}</p>
        <div aria-hidden className="mt-8 flex items-center gap-3">
          <span className="h-px w-12 bg-[var(--c-primary)]/50" />
          <span className="h-1.5 w-1.5 rotate-45 bg-[var(--c-primary)]" />
          <span className="h-px w-12 bg-[var(--c-primary)]/50" />
        </div>
        <h1 className="mt-8 max-w-4xl font-[family-name:var(--font-head)] text-[clamp(3rem,10vw,7rem)] leading-[1.02] text-[var(--c-fg)]">
          {slots.business_name}
        </h1>
        <p className="mt-6 max-w-lg font-[family-name:var(--font-head)] text-xl italic leading-relaxed text-[var(--c-fg)]/70 sm:text-2xl">
          {slots.tagline}
        </p>
        <div className="mt-12 flex flex-wrap items-center justify-center gap-5">
          <a
            href={slots.whatsapp_link}
            className="border border-[var(--c-primary)] px-9 py-3.5 text-sm font-semibold tracking-[0.15em] text-[var(--c-primary)] transition-colors hover:bg-[var(--c-primary)] hover:text-[var(--c-bg)]"
          >
            RESERVE A TABLE
          </a>
          <a href={`tel:${slots.phone}`} className="text-sm font-semibold tracking-[0.1em] text-[var(--c-fg)]/80">
            {slots.phone}
          </a>
        </div>
      </div>
    </section>
  );
}
