"use client";

import * as React from "react";
import { useRouter } from "next/navigation";
import { Dialog, DialogContent } from "@/components/ui/dialog";

const GO: Record<string, string> = {
  d: "/dashboard",
  s: "/scans",
  p: "/patients",
  r: "/reports",
  a: "/analytics",
};

const SHORTCUTS: [string, string][] = [
  ["⌘ / Ctrl + K", "Open command palette"],
  ["/", "Search"],
  ["G then D", "Go to dashboard"],
  ["G then S", "Go to review queue"],
  ["G then P", "Go to patients"],
  ["G then R", "Go to reports"],
  ["G then A", "Go to analytics"],
  ["C", "New scan"],
  ["?", "Show this help"],
];

function isTyping(el: EventTarget | null): boolean {
  const t = el as HTMLElement | null;
  return !!t && (t.tagName === "INPUT" || t.tagName === "TEXTAREA" || t.isContentEditable);
}

export function ShortcutsProvider() {
  const router = useRouter();
  const [helpOpen, setHelpOpen] = React.useState(false);
  const pendingG = React.useRef(false);

  React.useEffect(() => {
    let gTimer: ReturnType<typeof setTimeout>;
    const onKey = (e: KeyboardEvent) => {
      if (isTyping(e.target) || e.metaKey || e.ctrlKey || e.altKey) return;
      const k = e.key.toLowerCase();

      if (pendingG.current && GO[k]) {
        pendingG.current = false;
        router.push(GO[k]);
        return;
      }
      pendingG.current = false;

      if (k === "g") {
        pendingG.current = true;
        clearTimeout(gTimer);
        gTimer = setTimeout(() => (pendingG.current = false), 1200);
      } else if (k === "?") {
        setHelpOpen(true);
      } else if (k === "/") {
        e.preventDefault();
        window.dispatchEvent(new Event("open-command"));
      } else if (k === "c") {
        router.push("/scans/new");
      }
    };
    window.addEventListener("keydown", onKey);
    return () => {
      window.removeEventListener("keydown", onKey);
      clearTimeout(gTimer);
    };
  }, [router]);

  return (
    <Dialog open={helpOpen} onOpenChange={setHelpOpen}>
      <DialogContent className="max-w-md">
        <h2 className="mb-4 text-base font-semibold">Keyboard shortcuts</h2>
        <ul className="space-y-2">
          {SHORTCUTS.map(([keys, label]) => (
            <li key={label} className="flex items-center justify-between text-sm">
              <span className="text-muted-foreground">{label}</span>
              <kbd className="rounded-md border border-border bg-secondary px-2 py-0.5 font-mono text-xs">{keys}</kbd>
            </li>
          ))}
        </ul>
      </DialogContent>
    </Dialog>
  );
}
