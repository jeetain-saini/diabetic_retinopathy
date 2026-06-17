import { apiGet, apiSend, apiUpload, qs } from "./client";
import type { Page, Scan, ScanNote, ScanReport } from "@/lib/types";

export type ScanListParams = {
  page?: number;
  page_size?: number;
  patient_id?: string;
  severity?: number;
  min_severity?: number;
  status?: string;
  mine?: boolean;
  sort?: string;
  order?: "asc" | "desc";
};

export function listScans(params: ScanListParams = {}): Promise<Page<Scan>> {
  return apiGet<Page<Scan>>(`/scans${qs(params)}`);
}

export function getRecentScans(limit = 10): Promise<Scan[]> {
  return apiGet<Scan[]>(`/scans/recent${qs({ limit })}`);
}

export function getHighRiskScans(limit = 10): Promise<Scan[]> {
  return apiGet<Scan[]>(`/scans/high-risk${qs({ limit })}`);
}

export function getScan(id: string): Promise<Scan> {
  return apiGet<Scan>(`/scans/${id}`);
}

export interface ScanCreateResponse {
  scan: Scan;
  report: ScanReport | null;
  deduplicated: boolean;
}

export function createScan(file: File, patientId?: string): Promise<ScanCreateResponse> {
  const form = new FormData();
  form.append("file", file);
  if (patientId) form.append("patient_id", patientId);
  return apiUpload<ScanCreateResponse>("/scans", form);
}

export function assignScan(scanId: string, assigneeId: string | null): Promise<Scan> {
  return apiSend<Scan>(`/scans/${scanId}/assign`, "POST", { assignee_id: assigneeId });
}

export function listScanNotes(scanId: string): Promise<ScanNote[]> {
  return apiGet<ScanNote[]>(`/scans/${scanId}/notes`);
}

export function addScanNote(scanId: string, body: string): Promise<ScanNote> {
  return apiSend<ScanNote>(`/scans/${scanId}/notes`, "POST", { body });
}
