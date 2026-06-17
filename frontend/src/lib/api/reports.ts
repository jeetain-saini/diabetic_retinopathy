import { apiGet, qs } from "./client";
import type { Page } from "@/lib/types";

export interface Report {
  id: string;
  scan_id: string;
  report_json: Record<string, unknown>;
  created_at: string;
}

export function listReports(page = 1, page_size = 20): Promise<Page<Report>> {
  return apiGet<Page<Report>>(`/reports${qs({ page, page_size })}`);
}

export function getReport(id: string): Promise<Report> {
  return apiGet<Report>(`/reports/${id}`);
}
