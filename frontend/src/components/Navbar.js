/**
 * frontend/src/components/Navbar.js
 * ---------------------------------------------------------------------
 * Responsive top navigation bar with custom Starlight Stories emblem.
 */

"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";

export default function Navbar() {
  const pathname = usePathname();

  return (
    <header className="navbar">
      <div className="navbar-inner">
        <Link href="/" className="brand">
          {/* Custom SVG Storybook + Crescent Moon Emblem */}
          <svg className="brand-mark" viewBox="0 0 64 64" aria-hidden="true">
            <defs>
              <linearGradient id="navBg" x1="0%" y1="0%" x2="100%" y2="100%">
                <stop offset="0%" stopColor="#5e43f3" />
                <stop offset="100%" stopColor="#9b5de5" />
              </linearGradient>
              <linearGradient id="navGold" x1="0%" y1="0%" x2="100%" y2="100%">
                <stop offset="0%" stopColor="#ffe27a" />
                <stop offset="100%" stopColor="#ffb347" />
              </linearGradient>
            </defs>
            <rect width="64" height="64" rx="16" fill="url(#navBg)" />
            <path d="M41 13a10 10 0 1 0 9 14.5A8.5 8.5 0 0 1 41 13z" fill="url(#navGold)" />
            <circle cx="23" cy="18" r="2.3" fill="#ffe27a" />
            <path
              d="M12 28c7 0 14 2 20 6 6-4 13-6 20-6v21c-7 0-14 2-20 6-6-4-13-6-20-6V28z"
              fill="#fff9ef"
            />
            <path d="M32 34v21" stroke="#d8c7f7" strokeWidth="2" strokeLinecap="round" />
          </svg>

          <div>
            <span className="brand-title">Starlight Stories</span>
            <span className="brand-sub">Magical tales &amp; voices for kids</span>
          </div>
        </Link>

        <nav className="nav-links" aria-label="Main navigation">
          <Link href="/" className={pathname === "/" ? "nav-link active" : "nav-link"}>
            ✨ New Story
          </Link>
          <Link
            href="/stories"
            className={pathname.startsWith("/stories") ? "nav-link active" : "nav-link"}
          >
            📚 Bookshelf
          </Link>
        </nav>
      </div>
    </header>
  );
}
