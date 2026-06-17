"use client";

import Link from "next/link";
import { Upload, AlertTriangle } from "lucide-react";
import { PageHeader } from "@/components/page-header";
import { StatStrip } from "@/components/stat-strip";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Skeleton } from "@/components/ui/skeleton";
import { SeverityDistributionChart } from "@/components/charts/severity-distribution-chart";
import { RecentScansTable } from "@/components/recent-scans-table";
import { ActivityFeed } from "@/components/activity-feed";
import { useDashboardAnalytics, useHighRiskScans, useRecentScans } from "@/lib/api/hooks";

export default function DashboardPage() {
  const { data, isLoading } = useDashboardAnalytics();
  const highRisk = useHighRiskScans(8);
  const recent = useRecentScans(6);

  const total = data?.total_scans ?? 0;
  const todays = data?.scans_per_day?.at(-1)?.scans ?? 0;
  const stats = [
    { label: "Total scans", value: total.toLocaleString() },
    { label: "High-risk", value: String(data?.high_risk_cases ?? 0), hint: "Severe / proliferative" },
    { label: "Avg confidence", value: `${((data?.average_confidence ?? 0) * 100).toFixed(0)}%` },
    { label: "Scans today", value: String(todays) },
  ];

  return (
    <>
      <PageHeader
        title="Worklist"
        subtitle="Cases requiring attention, prioritized by clinical risk."
        action={
          <Button asChild>
            <Link href="/scans/new"><Upload className="size-4" /> New scan</Link>
          </Button>
        }
      />

      <StatStrip stats={stats} loading={isLoading} />

      <div className="grid gap-5 lg:grid-cols-[1.7fr_1fr]">
        {/* Review queue — the hero workflow surface */}
        <Card>
          <CardHeader className="flex-row items-center justify-between border-b border-border py-3">
            <CardTitle className="flex items-center gap-2 text-sm">
              <AlertTriangle className="size-4 text-[var(--sev-3)]" /> Review queue
              <span className="font-normal text-muted-foreground">· high-risk cases</span>
            </CardTitle>
            <Button asChild variant="ghost" size="sm"><Link href="/scans?min_severity=3">View all</Link></Button>
          </CardHeader>
          <CardContent className="px-0">
            <RecentScansTable scans={highRisk.data} loading={highRisk.isLoading} rows={5} />
          </CardContent>
        </Card>

        {/* Activity + severity mix */}
        <div className="space-y-5">
          <Card>
            <CardHeader className="border-b border-border py-3"><CardTitle className="text-sm">Activity</CardTitle></CardHeader>
            <CardContent className="py-3"><ActivityFeed /></CardContent>
          </Card>
          <Card>
            <CardHeader className="border-b border-border py-3"><CardTitle className="text-sm">Severity mix</CardTitle></CardHeader>
            <CardContent className="pt-4">
              {isLoading || !data ? <Skeleton className="h-[180px] w-full" /> : <SeverityDistributionChart data={data.severity_distribution} />}
            </CardContent>
          </Card>
        </div>
      </div>

      {/* Recent activity stream (secondary) */}
      <Card>
        <CardHeader className="flex-row items-center justify-between border-b border-border py-3">
          <CardTitle className="text-sm">Recent scans</CardTitle>
          <Button asChild variant="ghost" size="sm"><Link href="/scans">View all</Link></Button>
        </CardHeader>
        <CardContent className="px-0">
          <RecentScansTable scans={recent.data} loading={recent.isLoading} />
        </CardContent>
      </Card>
    </>
  );
}
