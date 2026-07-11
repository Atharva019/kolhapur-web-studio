// Theme = palette + font pair + shape language, applied as CSS custom properties on <body>.
// Palettes are grounded in Kolhapur's visual world (chai/copper, lal rassa/brass,
// laterite/monsoon, bazaar haldi/peacock) — not generic web defaults.
// Font families are wired up in fonts.ts (next/font, self-hosted into the static export).

export type Theme = {
  vibe: string;
  vars: Record<string, string>;
};

export const themes: Record<string, Theme> = {
  "cafe-warm": {
    vibe: "chai, copper kettle, cardamom — handmade and unhurried",
    vars: {
      "--c-bg": "#F7EDDF",
      "--c-fg": "#2D1B12",
      "--c-primary": "#B4551D",
      "--c-accent": "#3E6B4F",
      "--c-surface": "#EFDFC7",
      "--c-line": "#D9C3A5",
      "--radius": "14px",
      "--font-head": "var(--font-young-serif)",
      "--font-body": "var(--font-nunito-sans)",
    },
  },
  "restaurant-classic": {
    vibe: "lal rassa, ghee, brass thali — proud and traditional",
    vars: {
      "--c-bg": "#F6EFDE",
      "--c-fg": "#231710",
      "--c-primary": "#7A1E12",
      "--c-accent": "#B98A2E",
      "--c-surface": "#EFE4C9",
      "--c-line": "#D9C89F",
      "--radius": "4px",
      "--font-head": "var(--font-marcellus)",
      "--font-body": "var(--font-alegreya-sans)",
    },
  },
  "resort-luxe": {
    vibe: "Panhala laterite, monsoon forest at dusk — quiet luxury",
    vars: {
      "--c-bg": "#101815",
      "--c-fg": "#EFEAE0",
      "--c-primary": "#B99754",
      "--c-accent": "#A65A3A",
      "--c-surface": "#1A2620",
      "--c-line": "#31413A",
      "--radius": "2px",
      "--font-head": "var(--font-cormorant)",
      "--font-body": "var(--font-jost)",
    },
  },
  "modern-minimal": {
    vibe: "ink on bone, one electric line — city-modern",
    vars: {
      "--c-bg": "#F5F5F2",
      "--c-fg": "#131313",
      "--c-primary": "#131313",
      "--c-accent": "#2F5AF3",
      "--c-surface": "#EBEBE6",
      "--c-line": "#D8D8D0",
      "--radius": "0px",
      "--font-head": "var(--font-sora)",
      "--font-body": "var(--font-inter)",
    },
  },
  vibrant: {
    vibe: "bazaar at noon — haldi, chilli, peacock",
    vars: {
      "--c-bg": "#FAF1E3",
      "--c-fg": "#33170E",
      "--c-primary": "#D62828",
      "--c-accent": "#1B7FA6",
      "--c-surface": "#F6E3BC",
      "--c-line": "#E8CD96",
      "--radius": "10px",
      "--font-head": "var(--font-bricolage)",
      "--font-body": "var(--font-karla)",
    },
  },
  "premium-heirloom": {
    vibe: "candlelit wada, aged teak and brass, durbar frame — heirloom luxury",
    vars: {
      "--c-bg": "#171310",
      "--c-fg": "#EFE6D5",
      "--c-primary": "#B8934E",
      "--c-accent": "#93402F",
      "--c-surface": "#211B16",
      "--c-line": "#3A3128",
      "--radius": "0px",
      "--font-head": "var(--font-cormorant)",
      "--font-body": "var(--font-jost)",
    },
  },
  // Premium themes are picked per client (--theme on generate-preview), grounded in
  // the business itself — never rotated by hash like the standard pool.
  "premium-flame": {
    vibe: "palash blossom over a midnight lounge — flame, smoke, whisky amber",
    vars: {
      "--c-bg": "#14100E",
      "--c-fg": "#F3EAE2",
      "--c-primary": "#E67240",
      "--c-accent": "#B98A2E",
      "--c-surface": "#1E1713",
      "--c-line": "#3B2E25",
      "--radius": "2px",
      "--font-head": "var(--font-marcellus)",
      "--font-body": "var(--font-jost)",
    },
  },
  "premium-patisserie": {
    vibe: "butter, burnished copper, morning light on a marble counter",
    vars: {
      "--c-bg": "#FAF4EA",
      "--c-fg": "#33241A",
      "--c-primary": "#9C5A28",
      "--c-accent": "#7A8C5E",
      "--c-surface": "#F2E7D4",
      "--c-line": "#E2D3B8",
      "--radius": "18px",
      "--font-head": "var(--font-cormorant)",
      "--font-body": "var(--font-nunito-sans)",
    },
  },
  "premium-manuscript": {
    vibe: "india ink on aged paper, a sienna brushstroke — where stories are kept",
    vars: {
      "--c-bg": "#F4EFE4",
      "--c-fg": "#23262E",
      "--c-primary": "#2F4858",
      "--c-accent": "#B4552D",
      "--c-surface": "#ECE4D2",
      "--c-line": "#D9CEB6",
      "--radius": "6px",
      "--font-head": "var(--font-marcellus)",
      "--font-body": "var(--font-alegreya-sans)",
    },
  },
};
