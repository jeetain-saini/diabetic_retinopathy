"use client";

import { useRouter } from "next/navigation";
import { PageHeader } from "@/components/page-header";
import { Card, CardContent } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table";
import { SeverityBadge } from "@/components/severity-badge";
import { Badge } from "@/components/ui/badge";
import { useReports } from "@/lib/api/hooks";
import { formatRelativeTime } from "@/lib/utils";

export default function ReportsPage() {
  const { data, isLoading } = useReports();
  const router = useRouter();

  return (
    <>
      <PageHeader title="Reports queue" subtitle="Generated clinical reports awaiting review and sign-off." />
      <Card>
        <CardContent className="px-0">
          <Table>
            <TableHeader>
              <TableRow>
                <TableHead>Report</TableHead>
                <TableHead>Grade</TableHead>
                <TableHead>Confidence</TableHead>
                <TableHead>Status</TableHead>
                <TableHead className="text-right">Generated</TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {isLoading &&
                Array.from({ length: 6 }).map((_, i) => (
                  <TableRow key={i}>{Array.from({ length: 5 }).map((__, j) => (
                    <TableCell key={j}><Skeleton className="h-4 w-20" /></TableCell>))}</TableRow>
                ))}
              {!isLoading && data?.items.length === 0 && (
                <TableRow><TableCell colSpan={5} className="py-10 text-center text-sm text-muted-foreground">No reports yet.</TableCell></TableRow>
              )}
              {!isLoading && data?.items.map((r) => {
                const rj = (r.report_json ?? {}) as { label?: number; class_name?: string; confidence?: number };
                return (
                  <TableRow key={r.id} className="cursor-pointer" onClick={() => router.push(`/scans/${r.scan_id}`)}>
                    <TableCell className="font-mono text-xs">#{r.id.slice(0, 8)}</TableCell>
                    <TableCell>{rj.label != null ? <SeverityBadge label={rj.label} showGrade={false} /> : "—"}</TableCell>
                    <TableCell className="tabular-nums">{rj.confidence != null ? `${Math.round(rj.confidence * 100)}%` : "—"}</TableCell>
                    <TableCell><Badge variant="warning">Pending review</Badge></TableCell>
                    <TableCell className="text-right text-xs text-muted-foreground">{formatRelativeTime(r.created_at)}</TableCell>
                  </TableRow>
                );
              })}
            </TableBody>
          </Table>
        </CardContent>
      </Card>
      <p className="text-xs text-muted-foreground">Doctor review &amp; digital sign-off (PDF) lands in Phase 6.</p>
    </>
  );
}
