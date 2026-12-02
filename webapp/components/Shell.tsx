"use client";
import { useState } from "react";
import { usePathname } from "next/navigation";
import Link from "next/link";
import {
  ShieldCheck,
  ScanText,
  PanelsTopLeft,
  BookOpen,
  ChartColumn,
  Database,
  Network,
  Globe,
  ClipboardCheck,
  Briefcase,
  Library,
  Menu,
  Home,
} from "lucide-react";
import { sections } from "@/lib/shared";
const icons = [
  PanelsTopLeft,
  ScanText,
  ChartColumn,
  Database,
  Network,
  Globe,
  ClipboardCheck,
  Briefcase,
  BookOpen,
  Library,
];
export function Shell({ children }: { children: React.ReactNode }) {
  const [open, set] = useState(false),
    [query, search] = useState(""),
    path = usePathname();
  const current = sections[path.slice(1) as keyof typeof sections] || "Beranda";
  return (
    <div className={open ? "shell expanded" : "shell"}>
      <aside>
        <Link href="/" className="brand">
          <ShieldCheck /> ContentGuard
        </Link>
        <nav aria-label="Navigasi utama">
          <input
            aria-label="Cari menu"
            placeholder="Cari menu…"
            value={query}
            onChange={(e) => search(e.target.value)}
          />
          {[["", "Beranda"], ...Object.entries(sections)].map(([k, v], i) => {
            const Icon = i ? icons[i - 1] : Home;
            return (
              v.toLowerCase().includes(query.toLowerCase()) && (
                <Link
                  aria-current={path === "/" + k ? "page" : undefined}
                  href={"/" + k}
                  key={k}
                  onClick={() => set(false)}
                >
                  <Icon size={18} />
                  {v}
                </Link>
              )
            );
          })}
        </nav>
      </aside>
      <div className="stage">
        <header>
          <button
            aria-label="Tampilkan atau ciutkan menu"
            aria-expanded={open}
            onClick={() => set(!open)}
          >
            <Menu size={20} />
          </button>
          <span>ContentGuard &nbsp;/&nbsp; {current}</span>
        </header>
        <main>{children}</main>
      </div>
    </div>
  );
}
