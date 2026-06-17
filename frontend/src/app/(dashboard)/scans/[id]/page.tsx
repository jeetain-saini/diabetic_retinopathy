"use client";

import { useState } from "react";
import Link from "next/link";
import { useParams } from "next/navigation";
import { ArrowLeft, UserPlus, UserMinus, Send, Clock, Stethoscope, CheckCircle2 } from "lucide-react";
import { toast } from "sonner";
import { useScan, useScanNotes, useAddNote, useAssignScan } from "@/lib/api/hooks";
import { useAuth } from "@/lib/auth/context";
import { mediaUrl } from "@/lib/config";
import { formatMs, formatRelativeTime } from "@/lib/utils";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { Separator } from "@/components/ui/separator";
import { Skeleton } from "@/components/ui/skeleton";
import { Avatar, AvatarFallback } from "@/components/ui/avatar";
import { SeverityBadge } from "@/components/severity-badge";
import { ConfidenceRing } from "@/components/confidence-ring";
import { DicomViewer } from "@/components/dicom-viewer";

const SEV_VARS = ["--sev-0", "--sev-1", "--sev-2", "--sev-3", "--sev-4"];

export default function ScanWorkspacePage() {
  const id = String(useParams().id);
  const { user } = useAuth();
  const { data: scan, isLoading } = useScan(id);
  const notes = useScanNotes(id);
  const addNote = useAddNote(id);
  const assign = useAssignScan(id);
  const [note, setNote] = useState("");

  const sevColor = scan?.severity != null ? `var(${SEV_VARS[scan.severity]})` : "var(--muted-foreground)";

  async function submitNote() {
    if (!note.trim()) return;
    await addNote.mutateAsync(note.trim());
    setNote("");
    toast.success("Note added");
  }

  async function toggleAssign(toMe: boolean) {
    await assign.mutateAsync(toMe ? user!.id : null);
    toast.success(toMe ? "Assigned to you" : "Unassigned");
  }

  return (
    <>
      <div className="flex items-center gap-3">
        <Button asChild variant="ghost" size="icon"><Link href="/scans"><ArrowLeft className="size-4" /></Link></Button>
        <div>
          <h1 className="text-xl font-semibold tracking-tight">Scan review</h1>
          <p className="font-mono text-xs text-muted-foreground">#{id.slice(0, 8)}</p>
        </div>
        {scan && (
          <div className="ml-auto flex items-center gap-2">
            {scan.assigned_to ? (
              <>
                <Badge variant="outline" className="gap-1">Assigned · {scan.assignee_name ?? "—"}</Badge>
                <Button size="sm" variant="outline" onClick={() => toggleAssign(false)} disabled={assign.isPending}>
                  <UserMinus className="size-4" /> Unassign
                </Button>
              </>
            ) : (
              <Button size="sm" onClick={() => toggleAssign(true)} disabled={assign.isPending}>
                <UserPlus className="size-4" /> Assign to me
              </Button>
            )}
          </div>
        )}
      </div>

      {isLoading || !scan ? (
        <div className="grid gap-5 lg:grid-cols-[1.4fr_1fr]">
          <Skeleton className="aspect-square w-full" />
          <Skeleton className="h-96 w-full" />
        </div>
      ) : (
        <div className="grid gap-5 lg:grid-cols-[1.4fr_1fr]">
          {/* Viewer */}
          <div className="space-y-3">
            <DicomViewer src={mediaUrl(scan.image_url) ?? ""} />
            <div className="grid grid-cols-3 gap-2 text-xs">
              <Meta label="Captured" value={new Date(scan.created_at).toLocaleString()} />
              <Meta label="Quality" value={scan.quality_score != null ? scan.quality_score.toFixed(2) : "—"} />
              <Meta label="Model" value={scan.model_name ?? "—"} mono />
            </div>
          </div>

          {/* Clinical panel */}
          <div className="space-y-4">
            <Card>
              <CardContent className="flex items-center gap-5 p-5">
                <ConfidenceRing value={scan.confidence ?? 0} color={sevColor} size={108} />
                <div className="space-y-2">
                  {scan.severity != null ? <SeverityBadge label={scan.severity} /> : <Badge variant="secondary">Ungradable</Badge>}
                  <div className="text-xl font-semibold">{scan.class_name ?? "—"}</div>
                  <div className="flex items-center gap-3 text-xs text-muted-foreground">
                    <span><span className="font-medium text-foreground">Risk {scan.risk_score ?? 0}</span>/100</span>
                    <span className="inline-flex items-center gap-1"><Clock className="size-3" />{formatMs(scan.processing_time_ms ?? 0)}</span>
                  </div>
                </div>
              </CardContent>
            </Card>

            <Card>
              <CardHeader className="pb-2"><CardTitle className="text-sm">Findings</CardTitle></CardHeader>
              <CardContent>
                {scan.findings.length === 0 ? (
                  <p className="text-sm text-muted-foreground">No discrete lesions detected.</p>
                ) : (
                  <ul className="space-y-2">
                    {scan.findings.map((f) => (
                      <li key={f.name} className="flex gap-2 text-sm">
                        <span className="mt-1.5 size-1.5 shrink-0 rounded-full" style={{ background: sevColor }} />
                        <div><span className="font-medium capitalize">{f.name}</span>
                          <span className="text-muted-foreground"> — {f.description}</span></div>
                      </li>
                    ))}
                  </ul>
                )}
              </CardContent>
            </Card>

            {scan.recommendation && (
              <Card>
                <CardHeader className="pb-2">
                  <CardTitle className="flex items-center gap-2 text-sm"><Stethoscope className="size-4 text-primary" />Recommendation</CardTitle>
                </CardHeader>
                <CardContent className="space-y-2">
                  <div className="flex items-center gap-2 text-sm">
                    <Badge variant={scan.recommendation.urgency === "routine" ? "secondary" : "warning"} className="capitalize">
                      {scan.recommendation.urgency}
                    </Badge>
                    <span className="text-muted-foreground">Follow-up:</span>
                    <span className="font-medium">{scan.recommendation.follow_up_interval}</span>
                  </div>
                  <Separator />
                  <ul className="space-y-1.5">
                    {scan.recommendation.actions.map((a, i) => (
                      <li key={i} className="flex gap-2 text-sm"><CheckCircle2 className="mt-0.5 size-4 shrink-0 text-primary" />{a}</li>
                    ))}
                  </ul>
                </CardContent>
              </Card>
            )}

            {/* Notes */}
            <Card>
              <CardHeader className="pb-2"><CardTitle className="text-sm">Clinical notes</CardTitle></CardHeader>
              <CardContent className="space-y-3">
                <div className="flex gap-2">
                  <textarea
                    value={note} onChange={(e) => setNote(e.target.value)}
                    placeholder="Add a note for the care team…"
                    rows={2}
                    className="flex-1 resize-none rounded-lg border border-border bg-background px-3 py-2 text-sm outline-none focus:ring-2 focus:ring-ring"
                  />
                  <Button size="icon" onClick={submitNote} disabled={addNote.isPending || !note.trim()}>
                    <Send className="size-4" />
                  </Button>
                </div>
                <div className="space-y-3">
                  {notes.data?.length === 0 && <p className="text-sm text-muted-foreground">No notes yet.</p>}
                  {notes.data?.map((n) => (
                    <div key={n.id} className="flex gap-2.5">
                      <Avatar className="size-7"><AvatarFallback className="text-[10px]">{(n.author_name ?? "?").slice(0, 2).toUpperCase()}</AvatarFallback></Avatar>
                      <div className="flex-1 rounded-lg border border-border bg-secondary/30 px-3 py-2">
                        <div className="flex items-center justify-between">
                          <span className="text-xs font-medium">{n.author_name ?? "Unknown"}</span>
                          <span className="text-xs text-muted-foreground">{formatRelativeTime(n.created_at)}</span>
                        </div>
                        <p className="mt-1 text-sm">{n.body}</p>
                      </div>
                    </div>
                  ))}
                </div>
              </CardContent>
            </Card>
          </div>
        </div>
      )}
    </>
  );
}

function Meta({ label, value, mono }: { label: string; value: string; mono?: boolean }) {
  return (
    <div className="rounded-lg border border-border bg-secondary/30 px-3 py-2">
      <div className="text-muted-foreground">{label}</div>
      <div className={`mt-0.5 truncate font-medium ${mono ? "font-mono text-[11px]" : ""}`}>{value}</div>
    </div>
  );
}
