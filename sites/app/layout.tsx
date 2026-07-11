import type { CSSProperties, ReactNode } from "react";
import "./globals.css";
import { fontVariables } from "@/fonts";
import { themes } from "@/themes";
import config from "@/site.config.json";
import type { SiteConfig } from "@/types";

const site = config as SiteConfig;

export const metadata = {
  title: site.slots.business_name,
  description: site.slots.tagline,
};

// Premium themes get scroll-reveal sections; other tiers never load the script.
const REVEAL_JS = `document.body.classList.add("js");addEventListener("DOMContentLoaded",()=>{const io=new IntersectionObserver(es=>es.forEach(e=>{if(e.isIntersecting){e.target.classList.add("in-view");io.unobserve(e.target)}}),{threshold:0.15});document.querySelectorAll("main > section").forEach(s=>io.observe(s))});`;

export default function RootLayout({ children }: { children: ReactNode }) {
  const theme = themes[site.theme] ?? themes["modern-minimal"];
  const premium = site.theme.startsWith("premium");
  return (
    <html lang="en">
      <body className={premium ? `${fontVariables} anim-reveal` : fontVariables} style={theme.vars as CSSProperties}>
        {premium && <script dangerouslySetInnerHTML={{ __html: REVEAL_JS }} />}
        {site.preview && (
          <div className="fixed bottom-3 right-3 z-50 rounded-full bg-black/70 px-4 py-1.5 text-xs font-semibold text-white">
            Preview by Kolhapur Web Studio
          </div>
        )}
        {children}
      </body>
    </html>
  );
}
