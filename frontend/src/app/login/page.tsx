"use client";

import { Suspense, useState } from "react";
import { useRouter, useSearchParams } from "next/navigation";
import { motion } from "framer-motion";
import { Eye, Loader2, ShieldCheck } from "lucide-react";
import { useAuth } from "@/lib/auth/context";
import { ApiError } from "@/lib/api/client";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { ThemeToggle } from "@/components/theme-toggle";

const DEMO = [
  { role: "Admin", email: "admin@retinaiq.com", pw: "Admin@12345" },
  { role: "Doctor", email: "doctor@retinaiq.com", pw: "Doctor@12345" },
  { role: "Technician", email: "tech@retinaiq.com", pw: "Tech@12345" },
];

function LoginForm() {
  const { login } = useAuth();
  const router = useRouter();
  const next = useSearchParams().get("next") || "/dashboard";

  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  async function onSubmit(e: React.FormEvent) {
    e.preventDefault();
    setError(null);
    if (!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(email)) return setError("Enter a valid email address.");
    if (password.length < 1) return setError("Password is required.");
    setLoading(true);
    try {
      const me = await login(email, password);
      // Technicians have no analytics dashboard; send them to scans.
      const landing = next !== "/dashboard" ? next : me.role === "technician" ? "/scans" : "/dashboard";
      router.replace(landing);
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Unable to sign in. Please try again.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <motion.div
      initial={{ opacity: 0, y: 16 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.4, ease: "easeOut" }}
      className="w-full max-w-md rounded-2xl border border-border bg-card p-8 shadow-2xl"
    >
      <div className="mb-6 flex items-center gap-2.5">
        <span className="flex size-10 items-center justify-center rounded-xl bg-primary text-primary-foreground">
          <Eye className="size-5" />
        </span>
        <div>
          <div className="text-lg font-semibold tracking-tight">RetinaIQ</div>
          <div className="text-xs text-muted-foreground">Secure clinician sign-in</div>
        </div>
      </div>

      <form onSubmit={onSubmit} className="space-y-4">
        <div className="space-y-1.5">
          <Label htmlFor="email">Email</Label>
          <Input id="email" type="email" autoComplete="username" placeholder="you@hospital.org"
                 value={email} onChange={(e) => setEmail(e.target.value)} disabled={loading} required />
        </div>
        <div className="space-y-1.5">
          <Label htmlFor="password">Password</Label>
          <Input id="password" type="password" autoComplete="current-password" placeholder="••••••••"
                 value={password} onChange={(e) => setPassword(e.target.value)} disabled={loading} required />
        </div>

        {error && (
          <motion.p initial={{ opacity: 0 }} animate={{ opacity: 1 }}
                    className="rounded-md bg-destructive/10 px-3 py-2 text-sm text-destructive">
            {error}
          </motion.p>
        )}

        <Button type="submit" className="w-full" size="lg" disabled={loading}>
          {loading ? <Loader2 className="size-4 animate-spin" /> : <ShieldCheck className="size-4" />}
          {loading ? "Signing in…" : "Sign in"}
        </Button>

        <div className="text-center">
          <a href="/forgot-password" className="text-xs text-muted-foreground hover:text-foreground">
            Forgot password?
          </a>
        </div>
      </form>

      <div className="mt-6 rounded-lg border border-border bg-secondary/40 p-3">
        <div className="mb-1.5 text-xs font-medium text-muted-foreground">Demo accounts (click to fill)</div>
        <div className="flex flex-wrap gap-1.5">
          {DEMO.map((d) => (
            <button
              key={d.role}
              type="button"
              onClick={() => { setEmail(d.email); setPassword(d.pw); }}
              className="rounded-md border border-border bg-card px-2 py-1 text-xs hover:bg-accent"
            >
              {d.role}
            </button>
          ))}
        </div>
      </div>
    </motion.div>
  );
}

export default function LoginPage() {
  return (
    <div className="relative flex min-h-screen items-center justify-center bg-secondary/30 px-4">
      <div className="pointer-events-none absolute inset-x-0 top-0 h-0.5 bg-primary" />
      <div className="absolute right-4 top-4 z-10">
        <ThemeToggle />
      </div>
      <Suspense fallback={<div className="text-sm text-muted-foreground">Loading…</div>}>
        <LoginForm />
      </Suspense>
    </div>
  );
}
