import { cn } from "@/lib/utils";
import { SEVERITY_NAMES } from "@/lib/types";

const SEV_VARS = ["--sev-0", "--sev-1", "--sev-2", "--sev-3", "--sev-4"];

export function SeverityBadge({
  label,
  className,
  showGrade = true,
}: {
  label: number;
  className?: string;
  showGrade?: boolean;
}) {
  const idx = Math.max(0, Math.min(4, label));
  const color = `var(${SEV_VARS[idx]})`;
  const name = SEVERITY_NAMES[idx] ?? "Ungradable";
  return (
    <span
      className={cn(
        "inline-flex items-center gap-1.5 rounded-full px-2.5 py-0.5 text-xs font-semibold",
        className,
      )}
      style={{ backgroundColor: `color-mix(in srgb, ${color} 16%, transparent)`, color }}
    >
      <span className="size-1.5 rounded-full" style={{ backgroundColor: color }} />
      {name}
      {showGrade && <span className="opacity-70">· ICDR {idx}</span>}
    </span>
  );
}
