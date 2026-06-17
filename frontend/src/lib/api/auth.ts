import { API } from "@/lib/config";
import { apiGet, apiSend, ApiError } from "./client";
import { tokens } from "@/lib/auth/tokens";

export interface MeUser {
  id: string;
  email: string;
  full_name: string;
  role: "admin" | "doctor" | "technician" | string;
  is_active: boolean;
  last_login_at: string | null;
  created_at: string;
  permissions: string[];
}

export interface TokenResponse {
  access_token: string;
  refresh_token: string;
  token_type: string;
  expires_in: number;
}

export async function login(email: string, password: string): Promise<MeUser> {
  // Login itself must not carry a stale Authorization header, so call fetch directly.
  const res = await fetch(`${API}/auth/login`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ email, password }),
  });
  if (!res.ok) {
    let detail = "Login failed";
    try {
      detail = (await res.json()).detail ?? detail;
    } catch {
      /* ignore */
    }
    throw new ApiError(typeof detail === "string" ? detail : "Login failed", res.status);
  }
  const data: TokenResponse = await res.json();
  tokens.set(data.access_token, data.refresh_token);
  return getMe();
}

export function getMe(): Promise<MeUser> {
  return apiGet<MeUser>("/auth/me");
}

export async function logout(): Promise<void> {
  try {
    await apiSend("/auth/logout", "POST");
  } catch {
    /* best-effort */
  } finally {
    tokens.clear();
  }
}
