"use client";

import Link from "next/link";
import { Bell, AlertTriangle } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Popover, PopoverContent, PopoverTrigger } from "@/components/ui/popover";
import { SeverityBadge } from "@/components/severity-badge";
import { useHighRiskScans } from "@/lib/api/hooks";
import { useAuth } from "@/lib/auth/context";
import { formatRelativeTime } from "@/lib/utils";

export function NotificationsCenter() {
  const { hasPermission } = useAuth();
  const canSee = hasPermission("view_scans");
  const { data } = useHighRiskScans(8);
  const items = canSee ? data ?? [] : [];

  return (
    <Popover>
      <PopoverTrigger asChild>
        <Button variant="ghost" size="icon" aria-label="Notifications" className="relative">
          <Bell className="size-5" />
          {items.length > 0 && (
            <span className="absolute right-1.5 top-1.5 flex h-4 min-w-4 items-center justify-center rounded-full bg-destructive px-1 text-[10px] font-semibold text-destructive-foreground">
              {items.length}
            </span>
          )}
        </Button>
      </PopoverTrigger>
      <PopoverContent className="p-0">
        <div className="flex items-center justify-between border-b border-border px-3 py-2.5">
          <span className="text-sm font-semibold">Notifications</span>
          <span className="text-xs text-muted-foreground">High-risk cases</span>
        </div>
        <div className="max-h-80 overflow-y-auto">
          {items.length === 0 ? (
            <div className="px-3 py-8 text-center text-sm text-muted-foreground">You&apos;re all caught up.</div>
          ) : (
            items.map((s) => (
              <Link
                key={s.id}
                href={`/scans/${s.id}`}
                className="flex items-start gap-3 border-b border-border px-3 py-2.5 last:border-0 hover:bg-accent/50"
              >
                <span className="mt-0.5 flex size-7 shrink-0 items-center justify-center rounded-full bg-destructive/10 text-destructive">
                  <AlertTriangle className="size-3.5" />
                </span>
                <div className="min-w-0 flex-1">
                  <div className="flex items-center gap-2">
                    <span className="truncate text-sm font-medium">
                      {s.patient ? `${s.patient.first_name} ${s.patient.last_name}` : "Unassigned case"}
                    </span>
                    {s.severity !== null && <SeverityBadge label={s.severity} showGrade={false} />}
                  </div>
                  <div className="text-xs text-muted-foreground">
                    High-risk grade · {formatRelativeTime(s.created_at)}
                  </div>
                </div>
              </Link>
            ))
          )}
        </div>
      </PopoverContent>
    </Popover>
  );
}
