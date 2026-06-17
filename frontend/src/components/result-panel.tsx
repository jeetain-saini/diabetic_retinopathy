"use client";

import { motion } from "framer-motion";
import { AlertTriangle, CheckCircle2, Clock, Stethoscope } from "lucide-react";
import type { ScanReport } from "@/lib/types";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Separator } from "@/components/ui/separator";
import { SeverityBadge } from "@/components/severity-badge";
import { ConfidenceRing } from "@/components/confidence-ring";
import { formatMs } from "@/lib/utils";

const SEV_VARS = ["--sev-0", "--sev-1", "--sev-2", "--sev-3", "--sev-4"];

export function ResultPanel({ report }: { report: ScanReport }) {
  const sevColor = `var(${SEV_VARS[Math.max(0, Math.min(4, report.label))]})`;
  const urgent = report.recommendation.urgency;

  return (
    <motion.div
      initial={{ opacity: 0, y: 14 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.4, ease: "easeOut" }}
      className="space-y-4"
    >
      <Card>
        <CardContent className="flex flex-col items-center gap-6 p-6 sm:flex-row sm:items-center">
          <ConfidenceRing value={report.confidence} color={sevColor} />
          <div className="flex-1 space-y-3 text-center sm:text-left">
            <div className="flex flex-wrap items-center justify-center gap-2 sm:justify-start">
              <SeverityBadge label={report.label} />
              <Badge variant={report.referral_recommended ? "warning" : "success"}>
                {report.referral_recommended ? (
                  <span className="flex items-center gap-1">
                    <AlertTriangle className="size-3" /> Referral recommended
                  </span>
                ) : (
                  <span className="flex items-center gap-1">
                    <CheckCircle2 className="size-3" /> No referral
                  </span>
                )}
              </Badge>
            </div>
            <div>
              <div className="text-2xl font-semibold tracking-tight">{report.class_name}</div>
              <p className="mt-1 text-sm text-muted-foreground">{report.explanation.summary}</p>
            </div>
            <div className="flex flex-wrap items-center justify-center gap-3 text-xs text-muted-foreground sm:justify-start">
              <span className="inline-flex items-center gap-1">
                <span className="font-medium text-foreground">Risk {report.risk_score}</span>/100
              </span>
              <span className="inline-flex items-center gap-1">
                <Clock className="size-3.5" /> {formatMs(report.processing_ms)}
              </span>
              <span className="rounded-md bg-secondary px-2 py-0.5 font-mono">
                {report.classifier_backend}:{report.model_version}
              </span>
            </div>
          </div>
        </CardContent>
      </Card>

      <div className="grid gap-4 md:grid-cols-2">
        <Card>
          <CardHeader className="pb-3">
            <CardTitle className="text-base">Retinal findings</CardTitle>
          </CardHeader>
          <CardContent>
            {report.findings.length === 0 ? (
              <p className="text-sm text-muted-foreground">No discrete lesions detected.</p>
            ) : (
              <ul className="space-y-3">
                {report.findings.map((f) => (
                  <li key={f.name} className="flex gap-3">
                    <span className="mt-1.5 size-1.5 shrink-0 rounded-full bg-primary" />
                    <div>
                      <div className="text-sm font-medium capitalize">{f.name}</div>
                      <div className="text-xs text-muted-foreground">{f.description}</div>
                    </div>
                  </li>
                ))}
              </ul>
            )}
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="pb-3">
            <CardTitle className="flex items-center gap-2 text-base">
              <Stethoscope className="size-4 text-primary" /> Recommendation
            </CardTitle>
          </CardHeader>
          <CardContent className="space-y-3">
            <div className="flex items-center gap-2 text-sm">
              <Badge variant={urgent === "routine" ? "secondary" : "warning"} className="capitalize">
                {urgent}
              </Badge>
              <span className="text-muted-foreground">Follow-up:</span>
              <span className="font-medium">{report.recommendation.follow_up_interval}</span>
            </div>
            <Separator />
            <ul className="space-y-2">
              {report.recommendation.actions.map((a, i) => (
                <li key={i} className="flex gap-2 text-sm">
                  <CheckCircle2 className="mt-0.5 size-4 shrink-0 text-primary" />
                  {a}
                </li>
              ))}
            </ul>
          </CardContent>
        </Card>
      </div>

      <Card>
        <CardHeader className="pb-3">
          <CardTitle className="text-base">Clinical explanation</CardTitle>
        </CardHeader>
        <CardContent className="space-y-3">
          <p className="text-sm leading-relaxed text-muted-foreground">{report.explanation.detail}</p>
          <Separator />
          <div className="grid grid-cols-2 gap-3 text-xs sm:grid-cols-4">
            <Metric label="Quality score" value={report.quality.quality_score.toFixed(2)} />
            <Metric label="Blur variance" value={report.quality.blur_variance.toFixed(0)} />
            <Metric label="Brightness" value={report.quality.brightness.toFixed(2)} />
            <Metric label="Gradable" value={report.quality.is_gradable ? "Yes" : "No"} />
          </div>
        </CardContent>
      </Card>

      <p className="text-center text-xs text-muted-foreground">
        Decision-support only · not a substitute for clinical diagnosis.
      </p>
    </motion.div>
  );
}

function Metric({ label, value }: { label: string; value: string }) {
  return (
    <div className="rounded-lg border border-border bg-secondary/40 p-3">
      <div className="text-muted-foreground">{label}</div>
      <div className="mt-0.5 text-base font-semibold tabular-nums">{value}</div>
    </div>
  );
}
