"use client";

import {
  Area,
  AreaChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import type { ScansPerDay } from "@/lib/types";

export function ScanVolumeChart({ data }: { data: ScansPerDay[] }) {
  const fmtDay = (d: string) =>
    new Date(`${d}T00:00:00`).toLocaleDateString(undefined, { weekday: "short" });

  return (
    <ResponsiveContainer width="100%" height={260}>
      <AreaChart data={data} margin={{ left: -18, right: 6, top: 8 }}>
        <defs>
          <linearGradient id="gScans" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0%" stopColor="var(--primary)" stopOpacity={0.4} />
            <stop offset="100%" stopColor="var(--primary)" stopOpacity={0} />
          </linearGradient>
          <linearGradient id="gRisk" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0%" stopColor="var(--sev-4)" stopOpacity={0.35} />
            <stop offset="100%" stopColor="var(--sev-4)" stopOpacity={0} />
          </linearGradient>
        </defs>
        <CartesianGrid strokeDasharray="3 3" stroke="var(--border)" vertical={false} />
        <XAxis dataKey="day" tickFormatter={fmtDay} stroke="var(--muted-foreground)" fontSize={12} tickLine={false} axisLine={false} />
        <YAxis stroke="var(--muted-foreground)" fontSize={12} tickLine={false} axisLine={false} allowDecimals={false} />
        <Tooltip
          labelFormatter={(d) => new Date(`${d}T00:00:00`).toLocaleDateString()}
          contentStyle={{
            background: "var(--popover)",
            border: "1px solid var(--border)",
            borderRadius: 12,
            color: "var(--popover-foreground)",
            fontSize: 12,
          }}
        />
        <Area type="monotone" dataKey="scans" stroke="var(--primary)" strokeWidth={2} fill="url(#gScans)" name="Scans" />
        <Area type="monotone" dataKey="high_risk" stroke="var(--sev-4)" strokeWidth={2} fill="url(#gRisk)" name="High-risk" />
      </AreaChart>
    </ResponsiveContainer>
  );
}
