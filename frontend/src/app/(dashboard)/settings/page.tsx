"use client";

import { useTheme } from "next-themes";
import { Monitor, Moon, Sun, Keyboard } from "lucide-react";
import { PageHeader } from "@/components/page-header";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { RoleBadge } from "@/components/role-badge";
import { useAuth } from "@/lib/auth/context";
import { cn } from "@/lib/utils";

export default function SettingsPage() {
  const { theme, setTheme } = useTheme();
  const { user } = useAuth();

  const themes = [
    { id: "light", label: "Light", icon: Sun },
    { id: "dark", label: "Dark", icon: Moon },
    { id: "system", label: "System", icon: Monitor },
  ];

  return (
    <>
      <PageHeader title="Settings" subtitle="Appearance and account preferences." />

      <Card>
        <CardHeader className="border-b border-border py-3"><CardTitle className="text-sm">Appearance</CardTitle></CardHeader>
        <CardContent className="pt-4">
          <div className="grid max-w-md grid-cols-3 gap-2">
            {themes.map((t) => (
              <button key={t.id} onClick={() => setTheme(t.id)}
                className={cn("flex flex-col items-center gap-1.5 rounded-lg border px-3 py-3 text-sm transition-colors",
                  theme === t.id ? "border-primary bg-primary/5 text-primary" : "border-border hover:bg-accent")}>
                <t.icon className="size-4" /> {t.label}
              </button>
            ))}
          </div>
        </CardContent>
      </Card>

      <Card>
        <CardHeader className="border-b border-border py-3"><CardTitle className="text-sm">Account</CardTitle></CardHeader>
        <CardContent className="space-y-2 pt-4 text-sm">
          <Row label="Name" value={user?.full_name ?? "—"} />
          <Row label="Email" value={user?.email ?? "—"} />
          <Row label="Role" value={user ? <RoleBadge role={user.role} /> : "—"} />
        </CardContent>
      </Card>

      <Card>
        <CardHeader className="border-b border-border py-3">
          <CardTitle className="flex items-center gap-2 text-sm"><Keyboard className="size-4" /> Keyboard</CardTitle>
        </CardHeader>
        <CardContent className="flex items-center justify-between pt-4 text-sm">
          <span className="text-muted-foreground">Press <kbd className="rounded border border-border bg-secondary px-1.5 py-0.5 font-mono text-xs">?</kbd> anywhere to see all shortcuts.</span>
          <Button variant="outline" size="sm" onClick={() => window.dispatchEvent(new Event("open-command"))}>Open command palette</Button>
        </CardContent>
      </Card>
    </>
  );
}

function Row({ label, value }: { label: string; value: React.ReactNode }) {
  return (
    <div className="flex items-center justify-between border-b border-border py-2 last:border-0">
      <span className="text-muted-foreground">{label}</span>
      <span className="font-medium">{value}</span>
    </div>
  );
}
