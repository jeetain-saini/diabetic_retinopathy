"use client";

import { useRouter } from "next/navigation";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table";
import { Badge } from "@/components/ui/badge";
import { Skeleton } from "@/components/ui/skeleton";
import { SeverityBadge } from "@/components/severity-badge";
import type { Scan } from "@/lib/types";
import { formatRelativeTime } from "@/lib/utils";

export function RecentScansTable({
  scans,
  loading,
  rows = 6,
}: {
  scans?: Scan[];
  loading?: boolean;
  rows?: number;
}) {
  const router = useRouter();
  return (
    <Table>
      <TableHeader>
        <TableRow>
          <TableHead>Scan</TableHead>
          <TableHead>Patient</TableHead>
          <TableHead>Severity</TableHead>
          <TableHead>Confidence</TableHead>
          <TableHead>Assignee</TableHead>
          <TableHead>Status</TableHead>
          <TableHead className="text-right">Time</TableHead>
        </TableRow>
      </TableHeader>
      <TableBody>
        {loading &&
          Array.from({ length: rows }).map((_, i) => (
            <TableRow key={i}>
              {Array.from({ length: 7 }).map((__, j) => (
                <TableCell key={j}>
                  <Skeleton className="h-4 w-20" />
                </TableCell>
              ))}
            </TableRow>
          ))}

        {!loading && (!scans || scans.length === 0) && (
          <TableRow>
            <TableCell colSpan={7} className="py-10 text-center text-sm text-muted-foreground">
              No scans yet. Upload one from “New scan”.
            </TableCell>
          </TableRow>
        )}

        {!loading &&
          scans?.map((s) => (
            <TableRow key={s.id} className="cursor-pointer" onClick={() => router.push(`/scans/${s.id}`)}>
              <TableCell className="font-mono text-xs">#{s.id.slice(0, 8)}</TableCell>
              <TableCell>
                {s.patient ? (
                  <>
                    <div className="font-medium">
                      {s.patient.first_name} {s.patient.last_name}
                    </div>
                    <div className="text-xs text-muted-foreground">{s.patient.patient_identifier}</div>
                  </>
                ) : (
                  <span className="text-muted-foreground">Unassigned</span>
                )}
              </TableCell>
              <TableCell>
                {s.status === "ungradable" || s.severity === null ? (
                  <Badge variant="secondary">Ungradable</Badge>
                ) : (
                  <SeverityBadge label={s.severity} showGrade={false} />
                )}
              </TableCell>
              <TableCell className="tabular-nums">
                {s.confidence != null ? `${Math.round(s.confidence * 100)}%` : "—"}
              </TableCell>
              <TableCell className="text-sm text-muted-foreground">
                {s.assignee_name ?? <span className="text-muted-foreground/60">Unassigned</span>}
              </TableCell>
              <TableCell>
                <Badge variant={s.status === "completed" ? "success" : s.status === "ungradable" ? "secondary" : "warning"}>
                  {s.status}
                </Badge>
              </TableCell>
              <TableCell className="text-right text-xs text-muted-foreground">
                {formatRelativeTime(s.created_at)}
              </TableCell>
            </TableRow>
          ))}
      </TableBody>
    </Table>
  );
}
