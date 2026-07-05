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

export default function RootLayout({ children }: { children: ReactNode }) {
  const theme = themes[site.theme] ?? themes["modern-minimal"];
  return (
    <html lang="en">
      <body className={fontVariables} style={theme.vars as CSSProperties}>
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
