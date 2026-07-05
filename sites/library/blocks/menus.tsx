import type { Slots } from "@/types";

export function MenuGrid({ slots }: { slots: Slots }) {
  if (!slots.menu_items.length) return null;
  return (
    <section className="bg-[var(--c-surface)] px-6 py-16 sm:px-12">
      <h2 className="text-center font-[family-name:var(--font-head)] text-3xl font-bold text-[var(--c-fg)]">
        Our Menu
      </h2>
      <div className="mx-auto mt-10 grid max-w-4xl gap-6 sm:grid-cols-2">
        {slots.menu_items.map((item) => (
          <div key={item.name} className="rounded-lg bg-[var(--c-bg)] p-5">
            <div className="flex items-baseline justify-between gap-4">
              <h3 className="font-semibold text-[var(--c-primary)]">{item.name}</h3>
              {item.price && <span className="font-bold text-[var(--c-fg)]">{item.price}</span>}
            </div>
            {item.description && <p className="mt-2 text-sm text-[var(--c-fg)]/70">{item.description}</p>}
          </div>
        ))}
      </div>
    </section>
  );
}

export function ServicesList({ slots }: { slots: Slots }) {
  if (!slots.menu_items.length) return null;
  return (
    <section className="bg-[var(--c-bg)] px-6 py-16 sm:px-12">
      <h2 className="text-center font-[family-name:var(--font-head)] text-3xl font-bold text-[var(--c-fg)]">
        What We Offer
      </h2>
      <ul className="mx-auto mt-10 max-w-2xl divide-y divide-[var(--c-fg)]/10">
        {slots.menu_items.map((item) => (
          <li key={item.name} className="flex items-baseline justify-between gap-6 py-4">
            <div>
              <span className="font-semibold text-[var(--c-fg)]">{item.name}</span>
              {item.description && <p className="mt-1 text-sm text-[var(--c-fg)]/70">{item.description}</p>}
            </div>
            {item.price && <span className="whitespace-nowrap font-bold text-[var(--c-primary)]">{item.price}</span>}
          </li>
        ))}
      </ul>
    </section>
  );
}
