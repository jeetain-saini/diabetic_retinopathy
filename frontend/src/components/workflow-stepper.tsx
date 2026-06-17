"use client";

import { motion } from "framer-motion";
import { Check, Loader2 } from "lucide-react";
import { cn } from "@/lib/utils";

export const WORKFLOW_STEPS = [
  "Image Quality",
  "DR Classification",
  "Findings Extraction",
  "Clinical Explanation",
  "Recommendation",
  "Report",
];

export function WorkflowStepper({ active, done }: { active: number; done: boolean }) {
  return (
    <ol className="space-y-3">
      {WORKFLOW_STEPS.map((label, i) => {
        const state = done || i < active ? "done" : i === active ? "active" : "pending";
        return (
          <motion.li
            key={label}
            initial={{ opacity: 0, x: -8 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ delay: i * 0.05 }}
            className="flex items-center gap-3"
          >
            <span
              className={cn(
                "flex size-7 shrink-0 items-center justify-center rounded-full border text-xs font-medium",
                state === "done" && "border-primary bg-primary text-primary-foreground",
                state === "active" && "border-primary text-primary",
                state === "pending" && "border-border text-muted-foreground",
              )}
            >
              {state === "done" ? (
                <Check className="size-4" />
              ) : state === "active" ? (
                <Loader2 className="size-4 animate-spin" />
              ) : (
                i + 1
              )}
            </span>
            <span
              className={cn(
                "text-sm",
                state === "pending" ? "text-muted-foreground" : "font-medium text-foreground",
              )}
            >
              {label}
            </span>
          </motion.li>
        );
      })}
    </ol>
  );
}
