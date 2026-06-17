"use client";

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { getDashboardAnalytics } from "./analytics";
import { getActivity } from "./activity";
import { listReports } from "./reports";
import { type UserCreateInput, createUser, listUsers, updateUser } from "./users";
import {
  type ScanListParams,
  addScanNote,
  assignScan,
  createScan,
  getHighRiskScans,
  getRecentScans,
  getScan,
  listScanNotes,
  listScans,
} from "./scans";
import {
  type PatientInput,
  type PatientListParams,
  createPatient,
  deletePatient,
  getPatient,
  listPatients,
  updatePatient,
} from "./patients";

export const keys = {
  dashboard: ["analytics", "dashboard"] as const,
  recentScans: (limit: number) => ["scans", "recent", limit] as const,
  highRisk: (limit: number) => ["scans", "high-risk", limit] as const,
  scans: (params: ScanListParams) => ["scans", "list", params] as const,
  patients: (params: PatientListParams) => ["patients", "list", params] as const,
};

export function useDashboardAnalytics() {
  return useQuery({ queryKey: keys.dashboard, queryFn: getDashboardAnalytics });
}

export function useRecentScans(limit = 10) {
  return useQuery({ queryKey: keys.recentScans(limit), queryFn: () => getRecentScans(limit) });
}

export function useHighRiskScans(limit = 10) {
  return useQuery({ queryKey: keys.highRisk(limit), queryFn: () => getHighRiskScans(limit) });
}

export function useScans(params: ScanListParams) {
  return useQuery({ queryKey: keys.scans(params), queryFn: () => listScans(params) });
}

export function useScan(id: string) {
  return useQuery({ queryKey: ["scans", "detail", id], queryFn: () => getScan(id), enabled: !!id });
}

export function useScanNotes(id: string) {
  return useQuery({ queryKey: ["scans", "notes", id], queryFn: () => listScanNotes(id), enabled: !!id });
}

export function useActivity(limit = 20) {
  return useQuery({ queryKey: ["activity", limit], queryFn: () => getActivity(limit) });
}

export function useReports(page = 1) {
  return useQuery({ queryKey: ["reports", "list", page], queryFn: () => listReports(page, 25) });
}

export function useAddNote(scanId: string) {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (body: string) => addScanNote(scanId, body),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["scans", "notes", scanId] }),
  });
}

export function useAssignScan(scanId: string) {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (assigneeId: string | null) => assignScan(scanId, assigneeId),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ["scans"] });
    },
  });
}

export function usePatients(params: PatientListParams) {
  return useQuery({ queryKey: keys.patients(params), queryFn: () => listPatients(params) });
}

export function usePatient(id: string) {
  return useQuery({ queryKey: ["patients", "detail", id], queryFn: () => getPatient(id), enabled: !!id });
}

export function useUsers(q?: string) {
  return useQuery({ queryKey: ["users", "list", q], queryFn: () => listUsers(1, 50, q) });
}

export function useCreateUser() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (data: UserCreateInput) => createUser(data),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["users"] }),
  });
}

export function useUpdateUser() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: ({ id, data }: { id: string; data: Partial<UserCreateInput> }) => updateUser(id, data),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["users"] }),
  });
}

export function useCreateScan() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: ({ file, patientId }: { file: File; patientId?: string }) =>
      createScan(file, patientId),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ["scans"] });
      qc.invalidateQueries({ queryKey: keys.dashboard });
    },
  });
}

export function useCreatePatient() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (data: PatientInput) => createPatient(data),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["patients"] }),
  });
}

export function useUpdatePatient() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: ({ id, data }: { id: string; data: Partial<PatientInput> }) => updatePatient(id, data),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["patients"] }),
  });
}

export function useDeletePatient() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (id: string) => deletePatient(id),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["patients"] }),
  });
}
