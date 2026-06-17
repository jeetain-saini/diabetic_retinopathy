"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import { Search } from "lucide-react";
import { PageHeader } from "@/components/page-header";
import { Card, CardContent } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Skeleton } from "@/components/ui/skeleton";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table";
import { usePatients } from "@/lib/api/hooks";

export default function PatientsPage() {
  const [q, setQ] = useState("");
  const router = useRouter();
  const { data, isLoading } = usePatients({ q: q || undefined, page_size: 25 });

  return (
    <>
      <PageHeader title="Patients" subtitle="Registry of patients and their screening history." />

      <div className="relative max-w-sm">
        <Search className="pointer-events-none absolute left-3 top-1/2 size-4 -translate-y-1/2 text-muted-foreground" />
        <Input value={q} onChange={(e) => setQ(e.target.value)} placeholder="Search by name or MRN…" className="pl-9" />
      </div>

      <Card>
        <CardContent className="px-0">
          <Table>
            <TableHeader>
              <TableRow>
                <TableHead>Patient</TableHead>
                <TableHead>MRN</TableHead>
                <TableHead>Age / Sex</TableHead>
                <TableHead className="text-right">Scans</TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {isLoading &&
                Array.from({ length: 6 }).map((_, i) => (
                  <TableRow key={i}>{Array.from({ length: 4 }).map((__, j) => (
                    <TableCell key={j}><Skeleton className="h-4 w-24" /></TableCell>))}
                  </TableRow>
                ))}
              {!isLoading && data?.items.length === 0 && (
                <TableRow><TableCell colSpan={4} className="py-10 text-center text-sm text-muted-foreground">No patients found.</TableCell></TableRow>
              )}
              {!isLoading && data?.items.map((p) => (
                <TableRow key={p.id} className="cursor-pointer" onClick={() => router.push(`/patients/${p.id}`)}>
                  <TableCell className="font-medium">{p.first_name} {p.last_name}</TableCell>
                  <TableCell className="font-mono text-xs text-muted-foreground">{p.patient_identifier}</TableCell>
                  <TableCell className="text-sm text-muted-foreground">
                    {p.age ?? "—"}{p.gender ? ` · ${p.gender}` : ""}
                  </TableCell>
                  <TableCell className="text-right tabular-nums">{p.scan_count}</TableCell>
                </TableRow>
              ))}
            </TableBody>
          </Table>
        </CardContent>
      </Card>
    </>
  );
}
