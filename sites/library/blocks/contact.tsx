import type { Slots } from "@/types";

export function ContactMap({ slots }: { slots: Slots }) {
  return (
    <section className="bg-[var(--c-bg)] px-6 py-20 sm:px-12">
      <h2 className="text-center font-[family-name:var(--font-head)] text-4xl text-[var(--c-fg)]">Find Us</h2>
      <div aria-hidden className="mx-auto mt-5 h-px w-12 bg-[var(--c-primary)]/50" />
      <div className="mx-auto mt-12 grid max-w-4xl items-center gap-10 sm:grid-cols-2">
        <div>
          <p className="text-xs font-semibold tracking-[0.3em] text-[var(--c-accent)]">ADDRESS</p>
          <p className="mt-3 text-lg leading-relaxed text-[var(--c-fg)]">{slots.address}</p>
          <p className="mt-6 text-xs font-semibold tracking-[0.3em] text-[var(--c-accent)]">PHONE</p>
          <p className="mt-3">
            <a href={`tel:${slots.phone}`} className="font-[family-name:var(--font-head)] text-2xl text-[var(--c-fg)]">
              {slots.phone}
            </a>
          </p>
          <a
            href={slots.whatsapp_link}
            className="mt-8 inline-block rounded-[var(--radius)] bg-[var(--c-primary)] px-7 py-3 font-semibold text-[var(--c-bg)]"
          >
            Message us on WhatsApp
          </a>
        </div>
        {slots.map_embed ? (
          <iframe
            src={slots.map_embed}
            title="Map"
            className="h-72 w-full border-0"
            style={{ borderRadius: "var(--radius)" }}
            loading="lazy"
            referrerPolicy="no-referrer-when-downgrade"
          />
        ) : (
          <div aria-hidden className="h-72 bg-[var(--c-surface)]" style={{ borderRadius: "var(--radius)" }} />
        )}
      </div>
    </section>
  );
}

export function ContactFooter({ slots }: { slots: Slots }) {
  return (
    <footer className="border-t border-[var(--c-line)] bg-[var(--c-bg)] px-6 py-12 text-center">
      <p className="font-[family-name:var(--font-head)] text-2xl text-[var(--c-fg)]">{slots.business_name}</p>
      <p className="mt-3 text-sm text-[var(--c-fg)]/60">{slots.address}</p>
      <p className="mt-1 text-sm">
        <a href={`tel:${slots.phone}`} className="text-[var(--c-primary)]">
          {slots.phone}
        </a>
      </p>
      <p className="mt-6 text-xs tracking-wide text-[var(--c-fg)]/40">
        © {new Date().getFullYear()} {slots.business_name} · Kolhapur
      </p>
    </footer>
  );
}
