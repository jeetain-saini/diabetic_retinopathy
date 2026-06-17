"use client";

import * as React from "react";
import { useRouter } from "next/navigation";
import { type MeUser, getMe, login as apiLogin, logout as apiLogout } from "@/lib/api/auth";
import { tokens } from "@/lib/auth/tokens";

interface AuthState {
  user: MeUser | null;
  loading: boolean;
  login: (email: string, password: string) => Promise<MeUser>;
  logout: () => Promise<void>;
  hasPermission: (perm: string) => boolean;
  hasRole: (...roles: string[]) => boolean;
}

const AuthContext = React.createContext<AuthState | null>(null);

// Refresh the access token a little before its 15-minute expiry.
const SILENT_REFRESH_MS = 13 * 60 * 1000;

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const [user, setUser] = React.useState<MeUser | null>(null);
  const [loading, setLoading] = React.useState(true);
  const router = useRouter();

  React.useEffect(() => {
    let active = true;
    (async () => {
      if (!tokens.hasSession()) {
        setLoading(false);
        return;
      }
      try {
        const me = await getMe();
        if (active) setUser(me);
      } catch {
        tokens.clear();
      } finally {
        if (active) setLoading(false);
      }
    })();
    return () => {
      active = false;
    };
  }, []);

  // Silent refresh keeps the session alive across the access-token lifetime.
  React.useEffect(() => {
    if (!user) return;
    const id = setInterval(() => {
      getMe().catch(() => {/* client handles 401 + refresh */});
    }, SILENT_REFRESH_MS);
    return () => clearInterval(id);
  }, [user]);

  const login = React.useCallback(async (email: string, password: string) => {
    const me = await apiLogin(email, password);
    setUser(me);
    return me;
  }, []);

  const logout = React.useCallback(async () => {
    await apiLogout();
    setUser(null);
    router.push("/login");
  }, [router]);

  const hasPermission = React.useCallback(
    (perm: string) => !!user?.permissions.includes(perm),
    [user],
  );
  const hasRole = React.useCallback(
    (...roles: string[]) => !!user && roles.includes(user.role),
    [user],
  );

  const value: AuthState = { user, loading, login, logout, hasPermission, hasRole };
  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth(): AuthState {
  const ctx = React.useContext(AuthContext);
  if (!ctx) throw new Error("useAuth must be used within AuthProvider");
  return ctx;
}
