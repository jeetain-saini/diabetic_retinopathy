import { apiGet, apiSend, qs } from "./client";
import type { Page } from "@/lib/types";

export interface UserAccount {
  id: string;
  email: string;
  full_name: string;
  role: string;
  is_active: boolean;
  last_login_at: string | null;
  created_at: string;
}

export interface UserCreateInput {
  email: string;
  full_name: string;
  role: string;
  password: string;
  is_active?: boolean;
}

export function listUsers(page = 1, page_size = 50, q?: string): Promise<Page<UserAccount>> {
  return apiGet<Page<UserAccount>>(`/users${qs({ page, page_size, q })}`);
}

export function createUser(data: UserCreateInput): Promise<UserAccount> {
  return apiSend<UserAccount>("/users", "POST", data);
}

export function updateUser(id: string, data: Partial<UserCreateInput>): Promise<UserAccount> {
  return apiSend<UserAccount>(`/users/${id}`, "PUT", data);
}
