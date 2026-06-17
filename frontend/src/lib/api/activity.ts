import { apiGet, qs } from "./client";
import type { ActivityItem } from "@/lib/types";

export function getActivity(limit = 20): Promise<ActivityItem[]> {
  return apiGet<ActivityItem[]>(`/activity${qs({ limit })}`);
}
