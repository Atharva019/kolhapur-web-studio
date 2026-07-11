import type { ComponentType } from "react";
import type { Slots } from "@/types";
import { HeroCentered, HeroSplit, HeroBanner, HeroPremium } from "./blocks/heroes";
import { MenuGrid, ServicesList } from "./blocks/menus";
import { GalleryGrid, GalleryStrip } from "./blocks/galleries";
import { TestimonialsCards, TestimonialsSpotlight } from "./blocks/testimonials";
import { ContactMap, ContactFooter } from "./blocks/contact";
import { BookingForm } from "./blocks/booking";

export type BlockMeta = {
  id: string;
  type: "hero" | "menu" | "gallery" | "testimonials" | "contact" | "booking";
  tier_min: "starter" | "growth" | "premium";
  tags: string[];
  component: ComponentType<{ slots: Slots }>;
};

export const library: BlockMeta[] = [
  { id: "hero-centered", type: "hero", tier_min: "starter", tags: ["cafe", "minimal"], component: HeroCentered },
  { id: "hero-split", type: "hero", tier_min: "starter", tags: ["restaurant", "cta"], component: HeroSplit },
  { id: "hero-banner", type: "hero", tier_min: "starter", tags: ["resort", "fullscreen"], component: HeroBanner },
  { id: "hero-premium", type: "hero", tier_min: "premium", tags: ["fine-dine", "fullscreen", "animated"], component: HeroPremium },
  { id: "menu-grid", type: "menu", tier_min: "starter", tags: ["cafe", "restaurant"], component: MenuGrid },
  { id: "services-list", type: "menu", tier_min: "starter", tags: ["resort", "services"], component: ServicesList },
  { id: "gallery-grid", type: "gallery", tier_min: "growth", tags: ["photos"], component: GalleryGrid },
  { id: "gallery-strip", type: "gallery", tier_min: "growth", tags: ["photos", "scroll"], component: GalleryStrip },
  { id: "testimonials-cards", type: "testimonials", tier_min: "starter", tags: ["reviews"], component: TestimonialsCards },
  { id: "testimonials-spotlight", type: "testimonials", tier_min: "starter", tags: ["reviews", "single"], component: TestimonialsSpotlight },
  { id: "contact-map", type: "contact", tier_min: "growth", tags: ["maps"], component: ContactMap },
  { id: "contact-footer", type: "contact", tier_min: "starter", tags: ["footer"], component: ContactFooter },
  { id: "booking-form", type: "booking", tier_min: "premium", tags: ["resort", "whatsapp"], component: BookingForm },
];

export const blockById = Object.fromEntries(library.map((b) => [b.id, b]));
