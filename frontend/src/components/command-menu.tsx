"use client";

import * as React from "react";
import { useRouter } from "next/navigation";
import { useTheme } from "next-themes";
import {
  LayoutDashboard, ScanLine, Upload, Users, FileText, BarChart3,
  Settings, User as UserIcon, Moon, LogOut, CircleUser,
} from "lucide-react";
import { Dialog, DialogContent } from "@/components/ui/dialog";
import { Command, CommandEmpty, CommandGroup, CommandInput, CommandItem, CommandList } from "@/components/ui/command";
import { useAuth } from "@/lib/auth/context";
import { listPatients } from "@/lib/api/patients";
import type { Patient } from "@/lib/types";

const NAV = [
  { label: "Dashboard", href: "/dashboard", icon: LayoutDashboard, perm: "view_analytics" },
  { label: "Review queue", href: "/scans", icon: ScanLine },
  { label: "New scan", href: "/scans/new", icon: Upload, perm: "upload_scans" },
  { label: "Patients", href: "/patients", icon: Users },
  { label: "Reports", href: "/reports", icon: FileText, perm: "view_reports" },
  { label: "Analytics", href: "/analytics", icon: BarChart3, perm: "view_analytics" },
  { label: "User management", href: "/admin", icon: Settings, perm: "system_settings" },
  { label: "Profile", href: "/profile", icon: UserIcon },
];

export function CommandMenu() {
  const [open, setOpen] = React.useState(false);
  const [query, setQuery] = React.useState("");
  const [patients, setPatients] = React.useState<Patient[]>([]);
  const router = useRouter();
  const { hasPermission, logout } = useAuth();
  const { setTheme, theme } = useTheme();

  React.useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === "k") {
        e.preventDefault();
        setOpen((o) => !o);
      }
    };
    const onOpen = () => setOpen(true);
    window.addEventListener("keydown", onKey);
    window.addEventListener("open-command", onOpen);
    return () => {
      window.removeEventListener("keydown", onKey);
      window.removeEventListener("open-command", onOpen);
    };
  }, []);

  // Debounced patient search.
  React.useEffect(() => {
    if (query.trim().length < 2) {
      setPatients([]);
      return;
    }
    const id = setTimeout(() => {
      listPatients({ q: query, page_size: 6 }).then((p) => setPatients(p.items)).catch(() => setPatients([]));
    }, 200);
    return () => clearTimeout(id);
  }, [query]);

  const go = (href: string) => {
    setOpen(false);
    setQuery("");
    router.push(href);
  };

  const navItems = NAV.filter((n) => !n.perm || hasPermission(n.perm));

  return (
    <Dialog open={open} onOpenChange={setOpen}>
      <DialogContent hideClose className="max-w-xl gap-0 overflow-hidden p-0">
        <Command shouldFilter={false}>
          <CommandInput placeholder="Search patients, or jump to…" value={query} onValueChange={setQuery} />
          <CommandList>
            <CommandEmpty>No results.</CommandEmpty>

            {patients.length > 0 && (
              <CommandGroup heading="Patients">
                {patients.map((p) => (
                  <CommandItem key={p.id} onSelect={() => go(`/patients/${p.id}`)}>
                    <CircleUser className="size-4 text-muted-foreground" />
                    <span className="font-medium">{p.first_name} {p.last_name}</span>
                    <span className="ml-auto font-mono text-xs text-muted-foreground">{p.patient_identifier}</span>
                  </CommandItem>
                ))}
              </CommandGroup>
            )}

            <CommandGroup heading="Navigate">
              {navItems
                .filter((n) => !query || n.label.toLowerCase().includes(query.toLowerCase()))
                .map((n) => (
                  <CommandItem key={n.href} onSelect={() => go(n.href)}>
                    <n.icon className="size-4 text-muted-foreground" />
                    {n.label}
                  </CommandItem>
                ))}
            </CommandGroup>

            <CommandGroup heading="Actions">
              <CommandItem onSelect={() => { setTheme(theme === "dark" ? "light" : "dark"); setOpen(false); }}>
                <Moon className="size-4 text-muted-foreground" /> Toggle theme
              </CommandItem>
              <CommandItem onSelect={() => { setOpen(false); logout(); }}>
                <LogOut className="size-4 text-muted-foreground" /> Sign out
              </CommandItem>
            </CommandGroup>
          </CommandList>
        </Command>
      </DialogContent>
    </Dialog>
  );
}
