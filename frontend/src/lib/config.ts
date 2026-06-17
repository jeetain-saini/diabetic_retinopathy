export const API_BASE_URL =
  process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://127.0.0.1:8000";

export const API = `${API_BASE_URL}/api`;
export const API_V1 = `${API_BASE_URL}/api/v1`;

/** Prefix a server-relative media path (e.g. /uploads/...) with the API host. */
export function mediaUrl(path?: string | null): string | undefined {
  if (!path) return undefined;
  if (path.startsWith("http")) return path;
  return `${API_BASE_URL}${path}`;
}
