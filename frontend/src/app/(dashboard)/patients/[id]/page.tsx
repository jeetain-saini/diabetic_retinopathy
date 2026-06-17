"use client";

import Link from "next/link";
import { useParams } from "next/navigation";
import { ArrowLeft, Phone, Cake, IdCard, ScanLine } from "lucide-react";
import { usePatient, useScans } from "@/lib/api/hooks";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Skeleton } from "@/components/ui/skeleton";
import { Avatar, AvatarFallback } from "@/components/ui/avatar";
import { SeverityBadge } from "@/components/severity-badge";
import { Badge } from "@/components/ui/badge";

export default function PatientProfilePage() {
  const id = String(useParams().id);
  const { data: patient, isLoading } = usePatient(id);
  const scans = useScans({ patient_id: id, page_size: 50 });
  const items = scans.data?.items ?? [];

  return (
    <>
      <div className="flex items-center gap-3">
        <Button asChild variant="ghost" size="icon"><Link href="/patients"><ArrowLeft className="size-4" /></Link></Button>
        <h1 className="text-xl font-semibold tracking-tight">Patient profile</h1>
      </div>

      {isLoading || !patient ? (
        <Skeleton className="h-28 w-full" />
      ) : (
        <Card>
          <CardContent className="flex flex-col gap-5 p-5 sm:flex-row sm:items-center">
            <Avatar className="size-14">
              <AvatarFallback className="text-base">
                {(patient.first_name[0] + patient.last_name[0]).toUpperCase()}
              </AvatarFallback>
            </Avatar>
            <div className="flex-1">
              <div className="text-lg font-semibold">{patient.first_name} {patient.last_name}</div>
              <div className="mt-1 flex flex-wrap gap-x-4 gap-y-1 text-sm text-muted-foreground">
                <span className="inline-flex items-center gap-1.5"><IdCard className="size-3.5" />{patient.patient_identifier}</span>
                {patient.age != null && <span className="inline-flex items-center gap-1.5"><Cake className="size-3.5" />{patient.age}{patient.gender ? ` · ${patient.gender}` : ""}</span>}
                {patient.phone && <span className="inline-flex items-center gap-1.5"><Phone className="size-3.5" />{patient.phone}</span>}
              </div>
            </div>
            <Badge variant="outline" className="gap-1"><ScanLine className="size-3" /> {patient.scan_count} scans</Badge>
          </CardContent>
        </Card>
      )}

      <Card>
        <CardHeader className="border-b border-border py-3"><CardTitle className="text-sm">Screening timeline</CardTitle></CardHeader>
        <CardContent className="py-4">
          {scans.isLoading ? (
            <div className="space-y-3">{Array.from({ length: 3 }).map((_, i) => <Skeleton key={i} className="h-12 w-full" />)}</div>
          ) : items.length === 0 ? (
            <p className="py-6 text-center text-sm text-muted-foreground">No scans recorded for this patient.</p>
          ) : (
            <ol className="relative ml-3 border-l border-border">
              {items.map((s) => (
                <li key={s.id} className="relative mb-4 ml-5 last:mb-0">
                  <span className="absolute -left-[26px] top-1.5 size-2.5 rounded-full border-2 border-background"
                        style={{ background: s.severity != null ? `var(--sev-${s.severity})` : "var(--muted-foreground)" }} />
                  <Link href={`/scans/${s.id}`} className="block rounded-lg border border-border px-3 py-2.5 transition-colors hover:bg-accent/40">
                    <div className="flex items-center justify-between gap-3">
                      <div className="flex items-center gap-2">
                        {s.severity != null ? <SeverityBadge label={s.severity} showGrade={false} /> : <Badge variant="secondary">Ungradable</Badge>}
                        <span className="text-sm font-medium">{s.class_name ?? "—"}</span>
                        {s.confidence != null && <span className="text-xs text-muted-foreground tabular-nums">{Math.round(s.confidence * 100)}% conf</span>}
                      </div>
                      <span className="text-xs text-muted-foreground">{new Date(s.created_at).toLocaleDateString()}</span>
                    </div>
                  </Link>
                </li>
              ))}
            </ol>
          )}
        </CardContent>
      </Card>
    </>
  );
}
