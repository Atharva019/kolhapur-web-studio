import type { Slots } from "@/types";

// Empty/missing image URLs render as themed gradient tiles so previews never show broken images.
function Tile({ src, alt, className }: { src?: string; alt: string; className: string }) {
  if (src) {
    // eslint-disable-next-line @next/next/no-img-element
    return <img src={src} alt={alt} className={`${className} object-cover`} />;
  }
  return (
    <div
      aria-hidden
      className={className}
      style={{ background: "linear-gradient(135deg, var(--c-primary), var(--c-accent))", opacity: 0.75 }}
    />
  );
}

const PLACEHOLDER_COUNT = 6;

function imagesOrPlaceholders(slots: Slots): (string | undefined)[] {
  return slots.gallery_images.length ? slots.gallery_images : Array(PLACEHOLDER_COUNT).fill(undefined);
}

export function GalleryGrid({ slots }: { slots: Slots }) {
  return (
    <section className="bg-[var(--c-bg)] px-6 py-16 sm:px-12">
      <h2 className="text-center font-[family-name:var(--font-head)] text-3xl font-bold text-[var(--c-fg)]">
        Gallery
      </h2>
      <div className="mx-auto mt-10 grid max-w-4xl grid-cols-2 gap-3 sm:grid-cols-3">
        {imagesOrPlaceholders(slots).map((src, i) => (
          <Tile key={i} src={src} alt={`${slots.business_name} photo ${i + 1}`} className="h-36 w-full rounded-lg sm:h-44" />
        ))}
      </div>
    </section>
  );
}

export function GalleryStrip({ slots }: { slots: Slots }) {
  return (
    <section className="bg-[var(--c-surface)] py-14">
      <h2 className="text-center font-[family-name:var(--font-head)] text-3xl font-bold text-[var(--c-fg)]">
        A Look Inside
      </h2>
      <div className="mt-8 flex gap-3 overflow-x-auto px-6 pb-2">
        {imagesOrPlaceholders(slots).map((src, i) => (
          <Tile key={i} src={src} alt={`${slots.business_name} photo ${i + 1}`} className="h-48 w-64 flex-none rounded-lg" />
        ))}
      </div>
    </section>
  );
}
