/**
 * frontend/src/app/layout.js
 * ---------------------------------------------------------------------
 * Root layout shared across all pages (`/` and `/stories/...`).
 */

import "./globals.css";
import Navbar from "@/components/Navbar";

export const metadata = {
  title: "Starlight Stories — Magical Audio Tales for Kids",
  description: "Create enchanting bedtime stories and custom storyteller voices for children.",
};

export const viewport = {
  width: "device-width",
  initialScale: 1,
};

export default function RootLayout({ children }) {
  return (
    // suppressHydrationWarning prevents browser extensions (like Grammarly)
    // from triggering attribute warnings on <html> and <body>.
    <html lang="en" suppressHydrationWarning>
      <body suppressHydrationWarning>
        <Navbar />
        <main className="container">{children}</main>
      </body>
    </html>
  );
}
