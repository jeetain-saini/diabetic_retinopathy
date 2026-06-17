import { Construction } from "lucide-react";
import { Card, CardContent } from "@/components/ui/card";

export function ComingSoon({ phase, items }: { phase: string; items: string[] }) {
  return (
    <Card>
      <CardContent className="flex flex-col items-center gap-4 py-16 text-center">
        <span className="flex size-14 items-center justify-center rounded-2xl bg-primary/10 text-primary">
          <Construction className="size-7" />
        </span>
        <div>
          <div className="text-lg font-semibold">Planned for {phase}</div>
          <p className="mt-1 max-w-md text-sm text-muted-foreground">
            This screen is designed and on the roadmap. The backend foundation
            (schema, services) is being built to power it.
          </p>
        </div>
        <ul className="flex flex-wrap justify-center gap-2">
          {items.map((i) => (
            <li key={i} className="rounded-full border border-border bg-secondary/50 px-3 py-1 text-xs">
              {i}
            </li>
          ))}
        </ul>
      </CardContent>
    </Card>
  );
}
