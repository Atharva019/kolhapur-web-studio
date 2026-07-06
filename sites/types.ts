export type MenuItem = { name: string; price?: string; description?: string };
export type Review = { quote: string; author: string };

export type Slots = {
  business_name: string;
  tagline: string;
  about: string;
  menu_items: MenuItem[];
  gallery_images: string[]; // URLs; empty entries render as themed gradient placeholders
  review_quotes: Review[];
  phone: string;
  address: string;
  map_embed: string; // iframe src
  whatsapp_link: string;
};

export type Category = "cafe" | "restaurant" | "resort";

export type SiteConfig = {
  category: Category;
  blocks?: string[]; // tier-filtered override from BuildSpec; absent → full template list
  theme: string; // key of themes.ts
  preview: boolean; // true → watermark ribbon
  slots: Slots;
};
