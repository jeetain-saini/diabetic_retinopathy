import { apiGet } from "./client";
import type { DashboardAnalytics } from "@/lib/types";

export function getDashboardAnalytics(): Promise<DashboardAnalytics> {
  return apiGet<DashboardAnalytics>("/analytics/dashboard");
}
