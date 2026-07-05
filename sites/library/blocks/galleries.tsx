import type { Slots } from "@/types";

// Placeholder tiles vary in tone and angle per position so an image-less preview
// still reads as a curated wall, not a repeated gradient.
const TILE_STYLES = [
  { background: "linear-gradient(160deg, var(--c-primary), var(--c-accent))", opacity: 0.85 },
  { background: "var(--c-surface)" },
  { background: "linear-gradient(20deg, var(--c-accent), var(--c-primary))", opacity: 0.55 },
  { background: "linear-gradient(300deg, var(--c-primary) 40%, var(--c-surface))", opacity: 0.7 },
  { background: "var(--c-primary)", opacity: 0.9 },
  { background: "linear-gradient(200deg, var(--c-surface), var(--c-accent))", opacity: 0.6 },
];

function Tile({ src, alt, index, className }: { src?: string; alt: string; index: number; className: string }) {
  const rounded = { borderRadius: "var(--radius)" } as const;
  if (src) {
    // eslint-disable-next-line @next/next/no-img-element
    return <img src={src} alt={alt} className={`${className} object-cover`} style={rounded} />;
  }
  return <div aria-hidden className={className} style={{ ...TILE_STYLES[index % TILE_STYLES.length], ...rounded }} />;
}

const PLACEHOLDER_COUNT = 5;

function imagesOrPlaceholders(slots: Slots): (string | undefined)[] {
  return slots.gallery_images.length ? slots.gallery_images : Array(PLACEHOLDER_COUNT).fill(undefined);
}

export function GalleryGrid({ slots }: { slots: Slots }) {
  const items = imagesOrPlaceholders(slots);
  return (
    <section className="bg-[var(--c-bg)] px-6 py-20 sm:px-12">
      <h2 className="text-center font-[family-name:var(--font-head)] text-4xl text-[var(--c-fg)]">Gallery</h2>
      <div aria-hidden className="mx-auto mt-5 h-px w-12 bg-[var(--c-primary)]/50" />
      <div className="mx-auto mt-12 grid max-w-4xl grid-cols-2 gap-3 sm:grid-cols-3">
        {items.map((src, i) => (
          <Tile
            key={i}
            src={src}
            index={i}
            alt={`${slots.business_name} photo ${i + 1}`}
            className={`w-full ${i === 0 ? "col-span-2 h-52 sm:h-64" : "h-36 sm:h-44"}`}
          />
        ))}
      </div>
      {!slots.gallery_images.length && (
        <p className="mt-6 text-center text-xs tracking-wide text-[var(--c-fg)]/50">
          Your photos go here — we add them before launch
        </p>
      )}
    </section>
  );
}

export function GalleryStrip({ slots }: { slots: Slots }) {
  const items = imagesOrPlaceholders(slots);
  return (
    <section className="bg-[var(--c-bg)] py-20">
      <h2 className="text-center font-[family-name:var(--font-head)] text-4xl text-[var(--c-fg)]">A Look Inside</h2>
      <div aria-hidden className="mx-auto mt-5 h-px w-12 bg-[var(--c-primary)]/50" />
      <div className="mt-12 flex gap-3 overflow-x-auto px-6 pb-2">
        {items.map((src, i) => (
          <Tile
            key={i}
            src={src}
            index={i}
            alt={`${slots.business_name} photo ${i + 1}`}
            className={`flex-none ${i % 2 ? "h-52 w-44" : "h-52 w-72"}`}
          />
        ))}
      </div>
      {!slots.gallery_images.length && (
        <p className="mt-6 text-center text-xs tracking-wide text-[var(--c-fg)]/50">
          Your photos go here — we add them before launch
        </p>
      )}
    </section>
  );
}
