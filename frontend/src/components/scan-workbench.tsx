"use client";

import { useEffect, useRef, useState } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { Sparkles, X } from "lucide-react";
import { toast } from "sonner";
import { ApiError } from "@/lib/api/client";
import { useCreateScan } from "@/lib/api/hooks";
import type { ScanReport } from "@/lib/types";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";
import { ScanDropzone } from "@/components/scan-dropzone";
import { RetinaViewer } from "@/components/retina-viewer";
import { WorkflowStepper, WORKFLOW_STEPS } from "@/components/workflow-stepper";
import { ResultPanel } from "@/components/result-panel";

type Phase = "idle" | "analyzing" | "done" | "error";

export function ScanWorkbench() {
  const [file, setFile] = useState<File | null>(null);
  const [preview, setPreview] = useState<string | null>(null);
  const [phase, setPhase] = useState<Phase>("idle");
  const [activeStep, setActiveStep] = useState(0);
  const [report, setReport] = useState<ScanReport | null>(null);
  const stepTimer = useRef<ReturnType<typeof setInterval> | null>(null);
  const createScan = useCreateScan();

  useEffect(() => {
    return () => {
      if (stepTimer.current) clearInterval(stepTimer.current);
    };
  }, []);

  function pickFile(f: File) {
    setFile(f);
    setReport(null);
    setPhase("idle");
    setPreview((old) => {
      if (old) URL.revokeObjectURL(old);
      return URL.createObjectURL(f);
    });
  }

  function reset() {
    if (preview) URL.revokeObjectURL(preview);
    setFile(null);
    setPreview(null);
    setReport(null);
    setPhase("idle");
    setActiveStep(0);
  }

  async function runAnalysis() {
    if (!file) return;
    setPhase("analyzing");
    setActiveStep(0);

    // Optimistic stepper animation while the backend runs the real workflow.
    stepTimer.current = setInterval(() => {
      setActiveStep((s) => Math.min(s + 1, WORKFLOW_STEPS.length - 1));
    }, 900);

    try {
      const res = await createScan.mutateAsync({ file });
      if (stepTimer.current) clearInterval(stepTimer.current);
      const result = res.report;
      if (!result) throw new Error("No report was returned for this scan.");
      setActiveStep(WORKFLOW_STEPS.length);
      setReport(result);
      setPhase("done");
      toast.success(
        res.deduplicated ? "Existing analysis loaded (duplicate image)" : `Analysis complete — ${result.class_name}`,
        { description: `Confidence ${(result.confidence * 100).toFixed(0)}% · risk ${result.risk_score}/100` },
      );
    } catch (err) {
      if (stepTimer.current) clearInterval(stepTimer.current);
      setPhase("error");
      const msg = err instanceof ApiError ? err.message : "Could not reach the analysis API.";
      toast.error("Analysis failed", { description: msg });
    }
  }

  return (
    <div className="grid gap-6 lg:grid-cols-[minmax(0,1fr)_360px]">
      {/* Left: upload / result */}
      <div className="space-y-6">
        {!file && <ScanDropzone onFile={pickFile} />}

        {file && (
          <div className="grid gap-6 sm:grid-cols-2">
            <div className="space-y-3">
              {preview && <RetinaViewer src={preview} />}
              <div className="flex items-center justify-between text-xs text-muted-foreground">
                <span className="truncate">{file.name}</span>
                <button onClick={reset} className="inline-flex items-center gap-1 hover:text-foreground">
                  <X className="size-3.5" /> Remove
                </button>
              </div>
            </div>

            <div className="flex flex-col justify-center gap-3">
              <Button size="lg" onClick={runAnalysis} disabled={phase === "analyzing"}>
                <Sparkles className="size-4" />
                {phase === "analyzing" ? "Analyzing…" : phase === "done" ? "Re-analyze" : "Run analysis"}
              </Button>
              <p className="text-xs text-muted-foreground">
                Runs the 6-agent workflow on the backend: quality gate, Gemini grading,
                findings, explanation, and care pathway.
              </p>
            </div>
          </div>
        )}

        <AnimatePresence mode="wait">
          {phase === "analyzing" && (
            <motion.div key="loading" initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }}>
              <div className="grid gap-4 md:grid-cols-2">
                <Skeleton className="h-44 w-full" />
                <Skeleton className="h-44 w-full" />
                <Skeleton className="h-28 w-full md:col-span-2" />
              </div>
            </motion.div>
          )}
          {phase === "done" && report && <ResultPanel key="result" report={report} />}
        </AnimatePresence>
      </div>

      {/* Right: live workflow */}
      <Card className="h-fit lg:sticky lg:top-20">
        <CardHeader className="pb-3">
          <CardTitle className="text-base">Analysis pipeline</CardTitle>
        </CardHeader>
        <CardContent>
          <WorkflowStepper active={activeStep} done={phase === "done"} />
        </CardContent>
      </Card>
    </div>
  );
}
