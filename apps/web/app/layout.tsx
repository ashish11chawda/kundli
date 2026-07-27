import type { Metadata, Viewport } from "next";

import { Nav } from "@/components/Nav";

import "./globals.css";

export const metadata: Metadata = {
  title: "Kundli — your birth chart, explained",
  description:
    "An accurate Vedic birth chart with plain-English explanations. No prior knowledge needed.",
  manifest: "/manifest.json",
};

export const viewport: Viewport = {
  themeColor: [
    { media: "(prefers-color-scheme: light)", color: "#faf8f4" },
    { media: "(prefers-color-scheme: dark)", color: "#12141a" },
  ],
};

export default function RootLayout({
  children,
}: Readonly<{ children: React.ReactNode }>) {
  return (
    <html lang="en">
      <body>
        <Nav />
        <main className="mx-auto max-w-6xl px-4 py-6">{children}</main>
        <footer
          className="mx-auto max-w-6xl px-4 pb-10 pt-4 text-xs"
          style={{ color: "var(--muted)" }}
        >
          Planet positions from NASA JPL ephemerides. Ayanamsa, panchanga, dashas
          and divisional charts computed in-house.
          <br />
          For reflection and self-understanding — not medical, legal or financial
          advice. Nothing here is fixed or fated.
        </footer>
      </body>
    </html>
  );
}
