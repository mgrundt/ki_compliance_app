"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { BookOpen, LayoutDashboard, Scale, Wand2 } from "lucide-react";
import { cn } from "@/lib/utils";

const nav = [
  { href: "/", label: "Dashboard", icon: LayoutDashboard },
  { href: "/wizard", label: "Wizard", icon: Wand2 },
];

export function AppShell({ children }: { children: React.ReactNode }) {
  const pathname = usePathname();

  return (
    <div className="min-h-screen">
      <div className="pointer-events-none fixed inset-0 -z-10 bg-[radial-gradient(ellipse_at_top,_#e8f0f8_0%,_#f5f8fb_45%,_#eef3f8_100%)]" />
      <div className="mx-auto grid min-h-screen max-w-7xl gap-6 px-4 py-6 lg:grid-cols-[240px_1fr]">
        <aside className="h-fit rounded-2xl border border-[#d5e0ea] bg-white/80 p-5 shadow-sm backdrop-blur">
          <div className="mb-8 flex items-center gap-3">
            <div className="flex h-10 w-10 items-center justify-center rounded-lg bg-[var(--brand)] text-white">
              <Scale className="h-5 w-5" />
            </div>
            <div>
              <p className="font-[family-name:var(--font-display)] text-lg leading-tight text-[var(--brand)]">
                KI-Compliance
              </p>
              <p className="text-xs text-slate-500">Stadt Osnabrück</p>
            </div>
          </div>

          <nav className="space-y-1">
            {nav.map((item) => {
              const active = pathname === item.href || (item.href !== "/" && pathname.startsWith(item.href));
              const Icon = item.icon;
              return (
                <Link
                  key={item.href}
                  href={item.href}
                  className={cn(
                    "flex items-center gap-2 rounded-lg px-3 py-2 text-sm transition-colors",
                    active
                      ? "bg-[var(--brand)] text-white"
                      : "text-slate-700 hover:bg-[var(--brand-muted)] hover:text-[var(--brand)]"
                  )}
                >
                  <Icon className="h-4 w-4" />
                  {item.label}
                </Link>
              );
            })}
          </nav>

          <div className="mt-8 border-t border-[#e2eaf2] pt-4">
            <p className="mb-2 flex items-center gap-2 text-xs font-semibold uppercase tracking-wide text-slate-500">
              <BookOpen className="h-3.5 w-3.5" />
              Rechtsquellen
            </p>
            <a
              href="https://ai-act-service-desk.ec.europa.eu/de/ai-act-explorer"
              target="_blank"
              rel="noreferrer"
              className="text-sm text-[var(--brand)] underline-offset-2 hover:underline"
            >
              EU KI-VO Explorer
            </a>
            <p className="mt-1 text-xs text-slate-500">Verordnung (EU) 2024/1689</p>
          </div>
        </aside>

        <main className="min-w-0">{children}</main>
      </div>
    </div>
  );
}
