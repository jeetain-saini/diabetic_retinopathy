"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import {
  LayoutDashboard,
  ScanLine,
  Upload,
  Users,
  FileText,
  BarChart3,
  Settings,
  UserCog,
  Eye,
} from "lucide-react";
import { cn } from "@/lib/utils";
import { useAuth } from "@/lib/auth/context";

// `perm` gates visibility; undefined = visible to any authenticated user.
const NAV = [
  { href: "/dashboard", label: "Worklist", icon: LayoutDashboard, perm: "view_analytics" },
  { href: "/scans", label: "Review queue", icon: ScanLine },
  { href: "/scans/new", label: "New scan", icon: Upload, perm: "upload_scans" },
  { href: "/patients", label: "Patients", icon: Users },
  { href: "/reports", label: "Reports", icon: FileText, perm: "view_reports" },
  { href: "/analytics", label: "Analytics", icon: BarChart3, perm: "view_analytics" },
];

const NAV_SECONDARY = [
  { href: "/admin", label: "Users", icon: UserCog, perm: "system_settings" },
  { href: "/settings", label: "Settings", icon: Settings },
];

export function AppSidebar() {
  const pathname = usePathname();
  const { hasPermission } = useAuth();
  const items = NAV.filter((n) => !n.perm || hasPermission(n.perm));
  const secondary = NAV_SECONDARY.filter((n) => !n.perm || hasPermission(n.perm));

  const linkClass = (href: string) => {
    const active = pathname === href || (href !== "/dashboard" && pathname.startsWith(href));
    return cn(
      "flex items-center gap-3 rounded-lg px-3 py-2 text-sm font-medium transition-colors",
      active ? "bg-primary/10 text-primary" : "text-muted-foreground hover:bg-accent hover:text-accent-foreground",
    );
  };

  return (
    <aside className="hidden w-64 shrink-0 flex-col border-r border-border bg-sidebar lg:flex">
      <div className="flex h-16 items-center gap-2.5 px-6">
        <span className="flex size-9 items-center justify-center rounded-lg bg-primary text-primary-foreground">
          <Eye className="size-5" />
        </span>
        <div className="leading-tight">
          <div className="font-semibold tracking-tight">RetinaIQ</div>
          <div className="text-[11px] text-muted-foreground">DR Analysis Platform</div>
        </div>
      </div>

      <nav className="flex-1 space-y-1 px-3 py-4">
        <div className="px-3 pb-1 text-[10px] font-semibold uppercase tracking-wider text-muted-foreground/70">Clinical</div>
        {items.map(({ href, label, icon: Icon }) => (
          <Link key={href} href={href} className={linkClass(href)}>
            <Icon className="size-4.5" /> {label}
          </Link>
        ))}
        {secondary.length > 0 && (
          <>
            <div className="px-3 pb-1 pt-4 text-[10px] font-semibold uppercase tracking-wider text-muted-foreground/70">Manage</div>
            {secondary.map(({ href, label, icon: Icon }) => (
              <Link key={href} href={href} className={linkClass(href)}>
                <Icon className="size-4.5" /> {label}
              </Link>
            ))}
          </>
        )}
      </nav>

      <div className="m-3 flex items-center gap-2 rounded-lg border border-border bg-card px-3 py-2 text-xs text-muted-foreground">
        <span className="size-1.5 rounded-full bg-[var(--sev-0)]" />
        Secured · RBAC · audit
      </div>
    </aside>
  );
}
