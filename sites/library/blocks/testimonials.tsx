import type { Slots } from "@/types";

export function TestimonialsCards({ slots }: { slots: Slots }) {
  if (!slots.review_quotes.length) return null;
  return (
    <section className="bg-[var(--c-surface)] px-6 py-20 sm:px-12">
      <h2 className="text-center font-[family-name:var(--font-head)] text-4xl text-[var(--c-fg)]">What Guests Say</h2>
      <div aria-hidden className="mx-auto mt-5 h-px w-12 bg-[var(--c-primary)]/50" />
      <div className="mx-auto mt-12 grid max-w-4xl gap-6 sm:grid-cols-2">
        {slots.review_quotes.map((r) => (
          <blockquote
            key={r.author}
            className="border-l-2 border-[var(--c-primary)] bg-[var(--c-bg)] p-7"
            style={{ borderRadius: "var(--radius)" }}
          >
            <p className="font-[family-name:var(--font-head)] text-xl leading-relaxed text-[var(--c-fg)] [text-indent:-0.45em]">
              “{r.quote}”
            </p>
            <footer className="mt-5 text-xs font-semibold tracking-[0.2em] text-[var(--c-primary)]">
              {r.author.toUpperCase()}
            </footer>
          </blockquote>
        ))}
      </div>
    </section>
  );
}

export function TestimonialsSpotlight({ slots }: { slots: Slots }) {
  const first = slots.review_quotes[0];
  if (!first) return null;
  return (
    <section className="bg-[var(--c-bg)] px-6 py-24 text-center">
      <blockquote className="mx-auto max-w-2xl">
        <p className="font-[family-name:var(--font-head)] text-[clamp(1.6rem,4vw,2.4rem)] leading-snug text-[var(--c-fg)] [text-indent:-0.45em]">
          “{first.quote}”
        </p>
        <footer className="mt-8 text-xs font-semibold tracking-[0.25em] text-[var(--c-primary)]">
          {first.author.toUpperCase()}
        </footer>
      </blockquote>
    </section>
  );
}
