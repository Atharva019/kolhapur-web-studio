import type { Slots } from "@/types";

function Heading({ children }: { children: string }) {
  return (
    <header className="text-center">
      <h2 className="font-[family-name:var(--font-head)] text-4xl text-[var(--c-fg)]">{children}</h2>
      <div aria-hidden className="mx-auto mt-5 h-px w-12 bg-[var(--c-primary)]/50" />
    </header>
  );
}

// Dotted price leaders: the vernacular of a printed menu card, set in .leader (globals.css)
export function MenuGrid({ slots }: { slots: Slots }) {
  if (!slots.menu_items.length) return null;
  return (
    <section className="bg-[var(--c-surface)] px-6 py-20 sm:px-12">
      <Heading>Our Menu</Heading>
      <div className="mx-auto mt-12 grid max-w-3xl gap-x-14 gap-y-7 sm:grid-cols-2">
        {slots.menu_items.map((item) => (
          <div key={item.name}>
            <div className="leader">
              <h3 className="font-semibold text-[var(--c-fg)]">{item.name}</h3>
              {item.price && <span className="price font-[family-name:var(--font-head)] text-[var(--c-primary)]">{item.price}</span>}
            </div>
            {item.description && <p className="mt-1.5 text-sm leading-relaxed text-[var(--c-fg)]/65">{item.description}</p>}
          </div>
        ))}
      </div>
    </section>
  );
}

export function ServicesList({ slots }: { slots: Slots }) {
  if (!slots.menu_items.length) return null;
  return (
    <section className="bg-[var(--c-surface)] px-6 py-20 sm:px-12">
      <Heading>Stay & Experiences</Heading>
      <ul className="mx-auto mt-12 max-w-2xl space-y-7">
        {slots.menu_items.map((item) => (
          <li key={item.name}>
            <div className="leader">
              <span className="font-semibold text-[var(--c-fg)]">{item.name}</span>
              {item.price && <span className="price font-[family-name:var(--font-head)] text-lg text-[var(--c-primary)]">{item.price}</span>}
            </div>
            {item.description && <p className="mt-1.5 text-sm leading-relaxed text-[var(--c-fg)]/65">{item.description}</p>}
          </li>
        ))}
      </ul>
    </section>
  );
}
