"use client";

import { LogOut } from "lucide-react";
import { useAuth } from "@/lib/auth/context";
import { PageHeader } from "@/components/page-header";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Avatar, AvatarFallback } from "@/components/ui/avatar";
import { RoleBadge } from "@/components/role-badge";
import { Skeleton } from "@/components/ui/skeleton";

function initials(name?: string) {
  if (!name) return "?";
  return name.split(/\s+/).map((p) => p[0]).slice(0, 2).join("").toUpperCase();
}

export default function ProfilePage() {
  const { user, logout } = useAuth();

  return (
    <>
      <PageHeader title="Profile" subtitle="Your account and access level." />
      <Card>
        <CardContent className="flex flex-col gap-6 p-6 sm:flex-row sm:items-center">
          <Avatar className="size-16">
            <AvatarFallback className="text-lg">{initials(user?.full_name)}</AvatarFallback>
          </Avatar>
          <div className="flex-1 space-y-1">
            {user ? (
              <>
                <div className="flex items-center gap-2">
                  <span className="text-lg font-semibold">{user.full_name}</span>
                  <RoleBadge role={user.role} />
                </div>
                <div className="text-sm text-muted-foreground">{user.email}</div>
                <div className="text-xs text-muted-foreground">
                  Last login: {user.last_login_at ? new Date(user.last_login_at).toLocaleString() : "—"}
                </div>
              </>
            ) : (
              <Skeleton className="h-12 w-48" />
            )}
          </div>
          <Button variant="outline" onClick={() => logout()}>
            <LogOut className="size-4" /> Sign out
          </Button>
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle className="text-base">Your permissions</CardTitle>
        </CardHeader>
        <CardContent>
          {user ? (
            <div className="flex flex-wrap gap-2">
              {user.permissions.map((p) => (
                <span key={p} className="rounded-full border border-border bg-secondary/50 px-2.5 py-1 text-xs">
                  {p.replace(/_/g, " ")}
                </span>
              ))}
            </div>
          ) : (
            <Skeleton className="h-8 w-full" />
          )}
        </CardContent>
      </Card>
    </>
  );
}
