"use client";

import { Suspense, useEffect, useState } from "react";
import Link from "next/link";
import { useSearchParams } from "next/navigation";
import { Upload, ChevronLeft, ChevronRight, Bookmark, BookmarkPlus, Inbox, X } from "lucide-react";
import { PageHeader } from "@/components/page-header";
import { Card, CardContent } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { RecentScansTable } from "@/components/recent-scans-table";
import { useScans } from "@/lib/api/hooks";
import { SEVERITY_NAMES } from "@/lib/types";
import { cn } from "@/lib/utils";

interface Filter {
  min_severity?: number;
  status?: string;
  mine?: boolean;
}
const STORE = "rq_saved_filters";

function ScansInner() {
  const sp = useSearchParams();
  const [filter, setFilter] = useState<Filter>({});
  const [page, setPage] = useState(1);
  const [saved, setSaved] = useState<{ name: string; filter: Filter }[]>([]);
  const pageSize = 15;

  useEffect(() => {
    const ms = sp.get("min_severity");
    if (ms) setFilter((f) => ({ ...f, min_severity: Number(ms) }));
    try {
      setSaved(JSON.parse(localStorage.getItem(STORE) || "[]"));
    } catch {
      /* ignore */
    }
  }, [sp]);

  const { data, isLoading, isFetching } = useScans({ page, page_size: pageSize, ...filter });
  const pages = data?.pages ?? 1;

  const setF = (patch: Filter) => { setPage(1); setFilter((f) => ({ ...f, ...patch })); };
  const active = Object.values(filter).some((v) => v !== undefined && v !== false);

  function saveCurrent() {
    const name = prompt("Name this filter:");
    if (!name) return;
    const next = [...saved.filter((s) => s.name !== name), { name, filter }];
    setSaved(next);
    localStorage.setItem(STORE, JSON.stringify(next));
  }
  function removeSaved(name: string) {
    const next = saved.filter((s) => s.name !== name);
    setSaved(next);
    localStorage.setItem(STORE, JSON.stringify(next));
  }

  return (
    <>
      <PageHeader
        title="Review queue"
        subtitle="All diabetic retinopathy screenings."
        action={<Button asChild><Link href="/scans/new"><Upload className="size-4" /> New scan</Link></Button>}
      />

      {/* Filter bar */}
      <div className="flex flex-wrap items-center gap-2">
        <Select value={filter.min_severity ?? ""} onChange={(v) => setF({ min_severity: v === "" ? undefined : Number(v) })}
                options={[["", "All severities"], ["2", "Moderate+"], ["3", "High-risk (Severe+)"], ["4", "Proliferative"]]} />
        <Select value={filter.status ?? ""} onChange={(v) => setF({ status: v || undefined })}
                options={[["", "Any status"], ["completed", "Completed"], ["ungradable", "Ungradable"]]} />
        <Button variant={filter.mine ? "default" : "outline"} size="sm" onClick={() => setF({ mine: !filter.mine })}>
          <Inbox className="size-4" /> My queue
        </Button>

        <div className="ml-auto flex items-center gap-1.5">
          {saved.map((s) => (
            <span key={s.name} className="group inline-flex items-center">
              <button onClick={() => { setPage(1); setFilter(s.filter); }}
                      className="inline-flex items-center gap-1 rounded-l-md border border-border bg-card px-2 py-1 text-xs hover:bg-accent">
                <Bookmark className="size-3" /> {s.name}
              </button>
              <button onClick={() => removeSaved(s.name)}
                      className="rounded-r-md border border-l-0 border-border bg-card px-1 py-1 text-muted-foreground hover:bg-accent">
                <X className="size-3" />
              </button>
            </span>
          ))}
          {active && (
            <Button variant="ghost" size="sm" onClick={saveCurrent}><BookmarkPlus className="size-4" /> Save filter</Button>
          )}
        </div>
      </div>

      {active && (
        <div className="flex flex-wrap items-center gap-2 text-xs">
          <span className="text-muted-foreground">Active:</span>
          {filter.min_severity !== undefined && <Badge variant="outline">≥ {SEVERITY_NAMES[filter.min_severity]}</Badge>}
          {filter.status && <Badge variant="outline" className="capitalize">{filter.status}</Badge>}
          {filter.mine && <Badge variant="outline">Assigned to me</Badge>}
          <button onClick={() => setFilter({})} className="text-muted-foreground underline-offset-2 hover:underline">Clear</button>
        </div>
      )}

      <Card>
        <CardContent className="px-0">
          <RecentScansTable scans={data?.items} loading={isLoading} rows={pageSize} />
        </CardContent>
      </Card>

      <div className="flex items-center justify-between text-sm">
        <span className="text-muted-foreground">{data ? `${data.total} scans · page ${data.page} of ${pages}` : "—"}</span>
        <div className="flex gap-2">
          <Button variant="outline" size="sm" disabled={page <= 1 || isFetching} onClick={() => setPage((p) => Math.max(1, p - 1))}>
            <ChevronLeft className="size-4" /> Prev
          </Button>
          <Button variant="outline" size="sm" disabled={page >= pages || isFetching} onClick={() => setPage((p) => p + 1)}>
            Next <ChevronRight className="size-4" />
          </Button>
        </div>
      </div>
    </>
  );
}

function Select({ value, onChange, options }: {
  value: string | number; onChange: (v: string) => void; options: [string, string][];
}) {
  return (
    <select
      value={value}
      onChange={(e) => onChange(e.target.value)}
      className={cn("h-8 rounded-md border border-border bg-card px-2 text-sm outline-none focus:ring-2 focus:ring-ring")}
    >
      {options.map(([v, label]) => <option key={v} value={v}>{label}</option>)}
    </select>
  );
}

export default function ScansPage() {
  return (
    <Suspense fallback={<div className="text-sm text-muted-foreground">Loading…</div>}>
      <ScansInner />
    </Suspense>
  );
}
