import { apiGet, apiSend, qs } from "./client";
import type { Page, Patient } from "@/lib/types";

export type PatientListParams = {
  page?: number;
  page_size?: number;
  q?: string;
  sort?: string;
  order?: "asc" | "desc";
};

export interface PatientInput {
  patient_identifier: string;
  first_name: string;
  last_name: string;
  age?: number | null;
  gender?: string | null;
  phone?: string | null;
  notes?: string | null;
}

export function listPatients(params: PatientListParams = {}): Promise<Page<Patient>> {
  return apiGet<Page<Patient>>(`/patients${qs(params)}`);
}

export function getPatient(id: string): Promise<Patient> {
  return apiGet<Patient>(`/patients/${id}`);
}

export function createPatient(data: PatientInput): Promise<Patient> {
  return apiSend<Patient>("/patients", "POST", data);
}

export function updatePatient(id: string, data: Partial<PatientInput>): Promise<Patient> {
  return apiSend<Patient>(`/patients/${id}`, "PUT", data);
}

export function deletePatient(id: string): Promise<void> {
  return apiSend<void>(`/patients/${id}`, "DELETE");
}
