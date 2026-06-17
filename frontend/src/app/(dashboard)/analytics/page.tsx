"use client";

import { PageHeader } from "@/components/page-header";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";
import { ScanVolumeChart } from "@/components/charts/scan-volume-chart";
import { SeverityDistributionChart } from "@/components/charts/severity-distribution-chart";
import { useDashboardAnalytics } from "@/lib/api/hooks";

export default function AnalyticsPage() {
  const { data, isLoading } = useDashboardAnalytics();

  return (
    <>
      <PageHeader title="Analytics" subtitle="Scan, severity, confidence, and processing-time analytics." />
      <div className="grid gap-4 lg:grid-cols-3">
        <Card className="lg:col-span-2">
          <CardHeader>
            <CardTitle className="text-base">Scan volume & high-risk cases</CardTitle>
          </CardHeader>
          <CardContent>
            {isLoading || !data ? (
              <Skeleton className="h-[260px] w-full" />
            ) : (
              <ScanVolumeChart data={data.scans_per_day} />
            )}
          </CardContent>
        </Card>
        <Card>
          <CardHeader>
            <CardTitle className="text-base">Severity distribution</CardTitle>
          </CardHeader>
          <CardContent>
            {isLoading || !data ? (
              <Skeleton className="h-[180px] w-full" />
            ) : (
              <SeverityDistributionChart data={data.severity_distribution} />
            )}
          </CardContent>
        </Card>
      </div>
    </>
  );
}
