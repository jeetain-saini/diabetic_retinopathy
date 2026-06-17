// Mirrors the backend API contracts (app/schemas/*).

export const SEVERITY_NAMES = ["No DR", "Mild", "Moderate", "Severe", "Proliferative DR"];

export function severityToken(label: number): string {
  return `sev-${Math.max(0, Math.min(4, label))}`;
}

export interface Page<T> {
  items: T[];
  total: number;
  page: number;
  page_size: number;
  pages: number;
}

export interface PatientBrief {
  id: string;
  patient_identifier: string;
  first_name: string;
  last_name: string;
}

export interface Patient {
  id: string;
  patient_identifier: string;
  first_name: string;
  last_name: string;
  age: number | null;
  gender: string | null;
  phone: string | null;
  notes: string | null;
  created_at: string;
  updated_at: string;
  scan_count: number;
}

export interface Finding {
  name: string;
  description: string;
}

export interface Recommendation {
  referral_recommended: boolean;
  urgency: string;
  follow_up_interval: string;
  actions: string[];
}

export interface Scan {
  id: string;
  created_at: string;
  status: "completed" | "ungradable" | "failed" | string;
  severity: number | null;
  class_name: string | null;
  confidence: number | null;
  risk_score: number | null;
  quality_score: number | null;
  processing_time_ms: number | null;
  model_name: string | null;
  findings: Finding[];
  explanation: string | null;
  recommendation: Recommendation | null;
  image_hash: string;
  image_url: string | null;
  thumbnail_url: string | null;
  patient: PatientBrief | null;
  uploaded_by: string | null;
  assigned_to: string | null;
  assignee_name: string | null;
}

export interface ScanNote {
  id: string;
  body: string;
  author_id: string | null;
  author_name: string | null;
  created_at: string;
}

export interface ActivityItem {
  id: string;
  action: string;
  actor_name: string | null;
  resource_type: string;
  resource_id: string | null;
  created_at: string;
}

export interface SeverityBucket {
  label: number;
  name: string;
  value: number;
}

export interface ScansPerDay {
  day: string;
  scans: number;
  high_risk: number;
}

export interface DashboardAnalytics {
  total_scans: number;
  high_risk_cases: number;
  average_confidence: number;
  average_processing_time: number;
  severity_distribution: SeverityBucket[];
  scans_per_day: ScansPerDay[];
}

// Full structured report from POST /api/v1/scans/analyze (the scan workbench).
export interface ScanReport {
  label: number;
  class_name: string;
  confidence: number;
  risk_score: number;
  referral_recommended: boolean;
  quality: {
    is_gradable: boolean;
    quality_score: number;
    blur_variance: number;
    brightness: number;
    contrast: number;
    flags: string[];
    reason: string | null;
  };
  findings: Finding[];
  explanation: { summary: string; detail: string };
  recommendation: Recommendation;
  classifier_backend: string;
  model_version: string;
  processing_ms: number;
}
