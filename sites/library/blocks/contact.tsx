import type { Slots } from "@/types";

export function ContactMap({ slots }: { slots: Slots }) {
  return (
    <section className="bg-[var(--c-bg)] px-6 py-16 sm:px-12">
      <h2 className="text-center font-[family-name:var(--font-head)] text-3xl font-bold text-[var(--c-fg)]">
        Find Us
      </h2>
      <div className="mx-auto mt-10 grid max-w-4xl items-center gap-8 sm:grid-cols-2">
        <div className="space-y-4 text-[var(--c-fg)]">
          <p>{slots.address}</p>
          <p>
            <a href={`tel:${slots.phone}`} className="font-semibold text-[var(--c-primary)]">
              {slots.phone}
            </a>
          </p>
          <a
            href={slots.whatsapp_link}
            className="inline-block rounded-md bg-[var(--c-primary)] px-6 py-3 font-semibold text-[var(--c-bg)]"
          >
            Message us on WhatsApp
          </a>
        </div>
        {slots.map_embed ? (
          <iframe
            src={slots.map_embed}
            title="Map"
            className="h-64 w-full rounded-lg border-0"
            loading="lazy"
            referrerPolicy="no-referrer-when-downgrade"
          />
        ) : (
          <div aria-hidden className="h-64 rounded-lg bg-[var(--c-surface)]" />
        )}
      </div>
    </section>
  );
}

export function ContactFooter({ slots }: { slots: Slots }) {
  return (
    <footer className="bg-[var(--c-primary)] px-6 py-10 text-center text-[var(--c-bg)]">
      <p className="font-[family-name:var(--font-head)] text-xl font-bold">{slots.business_name}</p>
      <p className="mt-2 text-sm opacity-90">{slots.address}</p>
      <p className="mt-1 text-sm opacity-90">
        <a href={`tel:${slots.phone}`}>{slots.phone}</a>
      </p>
      <p className="mt-4 text-xs opacity-70">
        © {new Date().getFullYear()} {slots.business_name}
      </p>
    </footer>
  );
}
