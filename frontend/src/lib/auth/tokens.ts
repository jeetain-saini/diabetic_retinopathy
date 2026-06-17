// Token storage. Access/refresh live in localStorage (for the Authorization
// header); a lightweight non-HttpOnly cookie lets the Next middleware gate
// routes server-side. Real authz is enforced by the API via the JWT.

const ACCESS = "rq_access";
const REFRESH = "rq_refresh";
const SESSION_COOKIE = "rq_session";

const isBrowser = typeof window !== "undefined";

export const tokens = {
  access(): string | null {
    return isBrowser ? localStorage.getItem(ACCESS) : null;
  },
  refresh(): string | null {
    return isBrowser ? localStorage.getItem(REFRESH) : null;
  },
  set(access: string, refresh: string) {
    if (!isBrowser) return;
    localStorage.setItem(ACCESS, access);
    localStorage.setItem(REFRESH, refresh);
    document.cookie = `${SESSION_COOKIE}=1; path=/; max-age=${7 * 86400}; samesite=lax`;
  },
  clear() {
    if (!isBrowser) return;
    localStorage.removeItem(ACCESS);
    localStorage.removeItem(REFRESH);
    document.cookie = `${SESSION_COOKIE}=; path=/; max-age=0; samesite=lax`;
  },
  hasSession(): boolean {
    return isBrowser && !!localStorage.getItem(ACCESS);
  },
};
