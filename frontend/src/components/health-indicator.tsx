"use client";

import { useEffect, useState } from "react";
import { checkHealth } from "@/lib/api";
import { cn } from "@/lib/utils";

export function HealthIndicator() {
  const [ok, setOk] = useState<boolean | null>(null);

  useEffect(() => {
    let active = true;
    const ping = () => checkHealth().then((v) => active && setOk(v));
    ping();
    const id = setInterval(ping, 20000);
    return () => {
      active = false;
      clearInterval(id);
    };
  }, []);

  return (
    <div
      className="hidden items-center gap-2 rounded-full border border-border bg-card px-3 py-1.5 text-xs sm:flex"
      title="Backend API status"
    >
      <span
        className={cn(
          "size-2 rounded-full",
          ok === null ? "bg-muted-foreground animate-pulse" : ok ? "bg-emerald-500" : "bg-destructive",
        )}
      />
      <span className="text-muted-foreground">
        {ok === null ? "Checking…" : ok ? "API online" : "API offline"}
      </span>
    </div>
  );
}
