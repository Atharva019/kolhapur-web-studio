import type { Slots } from "@/types";

export function TestimonialsCards({ slots }: { slots: Slots }) {
  if (!slots.review_quotes.length) return null;
  return (
    <section className="bg-[var(--c-surface)] px-6 py-16 sm:px-12">
      <h2 className="text-center font-[family-name:var(--font-head)] text-3xl font-bold text-[var(--c-fg)]">
        What Guests Say
      </h2>
      <div className="mx-auto mt-10 grid max-w-4xl gap-6 sm:grid-cols-2">
        {slots.review_quotes.map((r) => (
          <blockquote key={r.author} className="rounded-lg bg-[var(--c-bg)] p-6">
            <p className="text-[var(--c-fg)]/90">“{r.quote}”</p>
            <footer className="mt-4 font-semibold text-[var(--c-primary)]">— {r.author}</footer>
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
    <section className="bg-[var(--c-bg)] px-6 py-20 text-center">
      <p className="text-5xl text-[var(--c-accent)]">“</p>
      <blockquote className="mx-auto max-w-2xl">
        <p className="font-[family-name:var(--font-head)] text-2xl text-[var(--c-fg)]">{first.quote}</p>
        <footer className="mt-6 font-semibold text-[var(--c-primary)]">— {first.author}</footer>
      </blockquote>
    </section>
  );
}
