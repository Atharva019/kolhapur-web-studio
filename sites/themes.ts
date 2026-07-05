// Theme = palette + font pair, applied as CSS custom properties on <body>.
// ponytail: system font stacks, no webfonts — zero network at build, swap for next/font when clients demand brand fonts.

export type Theme = {
  vibe: string;
  vars: Record<string, string>;
};

export const themes: Record<string, Theme> = {
  "cafe-warm": {
    vibe: "cozy, earthy, handmade",
    vars: {
      "--c-bg": "#FFF8F0",
      "--c-fg": "#3E2723",
      "--c-primary": "#A0522D",
      "--c-accent": "#E8B04B",
      "--c-surface": "#F6EADD",
      "--font-head": "Georgia, 'Times New Roman', serif",
      "--font-body": "system-ui, -apple-system, sans-serif",
    },
  },
  "resort-luxe": {
    vibe: "dark, gold, premium",
    vars: {
      "--c-bg": "#0F1E1C",
      "--c-fg": "#F2EDE4",
      "--c-primary": "#C9A227",
      "--c-accent": "#4E8A6E",
      "--c-surface": "#1A2E2B",
      "--font-head": "'Palatino Linotype', Palatino, Georgia, serif",
      "--font-body": "Georgia, serif",
    },
  },
  "restaurant-classic": {
    vibe: "white tablecloth, deep red, timeless",
    vars: {
      "--c-bg": "#FFFDF7",
      "--c-fg": "#1F1A17",
      "--c-primary": "#8C1C13",
      "--c-accent": "#D4A017",
      "--c-surface": "#F5EFE3",
      "--font-head": "Georgia, 'Times New Roman', serif",
      "--font-body": "Verdana, Geneva, sans-serif",
    },
  },
  "modern-minimal": {
    vibe: "clean, monochrome, airy",
    vars: {
      "--c-bg": "#FAFAFA",
      "--c-fg": "#171717",
      "--c-primary": "#111827",
      "--c-accent": "#6366F1",
      "--c-surface": "#EFEFEF",
      "--font-head": "system-ui, -apple-system, sans-serif",
      "--font-body": "system-ui, -apple-system, sans-serif",
    },
  },
  vibrant: {
    vibe: "bold, sunny, energetic",
    vars: {
      "--c-bg": "#FFF7ED",
      "--c-fg": "#431407",
      "--c-primary": "#EA580C",
      "--c-accent": "#0EA5E9",
      "--c-surface": "#FFEDD5",
      "--font-head": "'Trebuchet MS', Tahoma, sans-serif",
      "--font-body": "system-ui, -apple-system, sans-serif",
    },
  },
};
