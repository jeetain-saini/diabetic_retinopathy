"use client";

import {
  Activity, Upload, UserPlus, FileText, MessageSquare, UserCog, LogIn, type LucideIcon,
} from "lucide-react";
import { useActivity } from "@/lib/api/hooks";
import { Skeleton } from "@/components/ui/skeleton";
import { formatRelativeTime } from "@/lib/utils";

const META: Record<string, { icon: LucideIcon; label: string }> = {
  LOGIN: { icon: LogIn, label: "signed in" },
  UPLOAD_SCAN: { icon: Upload, label: "uploaded a scan" },
  ASSIGN_SCAN: { icon: UserPlus, label: "assigned a scan" },
  ADD_NOTE: { icon: MessageSquare, label: "added a note" },
  VIEW_REPORT: { icon: FileText, label: "viewed a report" },
  CREATE_PATIENT: { icon: UserPlus, label: "registered a patient" },
  UPDATE_PATIENT: { icon: UserCog, label: "updated a patient" },
  CREATE_USER: { icon: UserCog, label: "created a user" },
};

export function ActivityFeed() {
  const { data, isLoading } = useActivity(15);

  if (isLoading) {
    return (
      <div className="space-y-3">
        {Array.from({ length: 5 }).map((_, i) => <Skeleton key={i} className="h-9 w-full" />)}
      </div>
    );
  }
  if (!data || data.length === 0) {
    return <p className="py-6 text-center text-sm text-muted-foreground">No recent activity.</p>;
  }

  return (
    <ol className="space-y-0.5">
      {data.map((a) => {
        const m = META[a.action] ?? { icon: Activity, label: a.action.toLowerCase().replace(/_/g, " ") };
        const Icon = m.icon;
        return (
          <li key={a.id} className="flex items-center gap-3 rounded-md px-1 py-1.5 text-sm">
            <span className="flex size-7 shrink-0 items-center justify-center rounded-full bg-secondary text-muted-foreground">
              <Icon className="size-3.5" />
            </span>
            <span className="min-w-0 flex-1 truncate">
              <span className="font-medium">{a.actor_name ?? "Someone"}</span>{" "}
              <span className="text-muted-foreground">{m.label}</span>
            </span>
            <span className="shrink-0 text-xs text-muted-foreground">{formatRelativeTime(a.created_at)}</span>
          </li>
        );
      })}
    </ol>
  );
}
