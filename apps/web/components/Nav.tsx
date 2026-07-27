"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";

const TABS = [
  { href: "/", label: "Birth details" },
  { href: "/chart", label: "Chart" },
  { href: "/timeline", label: "Life timeline" },
  { href: "/today", label: "Today" },
  { href: "/learn", label: "Learn" },
  { href: "/report", label: "PDF report" },
];

export function Nav() {
  const pathname = usePathname();

  return (
    <header style={{ borderBottom: "1px solid var(--line)" }}>
      <div className="mx-auto flex max-w-6xl flex-wrap items-center gap-x-6 gap-y-2 px-4 py-3">
        <Link href="/" className="text-base font-semibold">
          Kundli
        </Link>
        <nav className="scroll-x flex gap-1">
          {TABS.map((tab) => {
            const active =
              tab.href === "/" ? pathname === "/" : pathname.startsWith(tab.href);
            return (
              <Link
                key={tab.href}
                href={tab.href}
                className="whitespace-nowrap rounded-lg px-3 py-1.5 text-sm"
                style={{
                  background: active ? "var(--soft)" : "transparent",
                  color: active ? "var(--ink)" : "var(--muted)",
                  fontWeight: active ? 600 : 400,
                }}
              >
                {tab.label}
              </Link>
            );
          })}
        </nav>
      </div>
    </header>
  );
}
