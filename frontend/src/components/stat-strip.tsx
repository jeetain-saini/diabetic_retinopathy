"use client";

import { Card } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";

export interface Stat {
  label: string;
  value: string;
  hint?: string;
}

export function StatStrip({ stats, loading }: { stats: Stat[]; loading?: boolean }) {
  return (
    <Card className="grid grid-cols-2 divide-y divide-border sm:grid-cols-4 sm:divide-x sm:divide-y-0">
      {(loading ? Array.from({ length: 4 }).map(() => null) : stats).map((s, i) => (
        <div key={i} className="px-5 py-4">
          {s ? (
            <>
              <div className="text-xs font-medium uppercase tracking-wide text-muted-foreground">{s.label}</div>
              <div className="mt-1.5 text-2xl font-semibold tabular-nums tracking-tight">{s.value}</div>
              {s.hint && <div className="text-xs text-muted-foreground">{s.hint}</div>}
            </>
          ) : (
            <Skeleton className="h-12 w-full" />
          )}
        </div>
      ))}
    </Card>
  );
}
