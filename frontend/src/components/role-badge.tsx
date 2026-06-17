import { cn } from "@/lib/utils";

const STYLES: Record<string, string> = {
  admin: "bg-primary/15 text-primary",
  doctor: "bg-emerald-500/15 text-emerald-600 dark:text-emerald-400",
  technician: "bg-amber-500/15 text-amber-600 dark:text-amber-400",
};

export function RoleBadge({ role, className }: { role: string; className?: string }) {
  return (
    <span
      className={cn(
        "inline-flex items-center rounded-full px-2 py-0.5 text-xs font-medium capitalize",
        STYLES[role] ?? "bg-secondary text-secondary-foreground",
        className,
      )}
    >
      {role}
    </span>
  );
}
