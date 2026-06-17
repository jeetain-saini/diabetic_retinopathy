"use client";

import { useState } from "react";
import { UserPlus, ShieldCheck } from "lucide-react";
import { toast } from "sonner";
import { PageHeader } from "@/components/page-header";
import { Card, CardContent } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Skeleton } from "@/components/ui/skeleton";
import { Dialog, DialogContent, DialogTrigger } from "@/components/ui/dialog";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table";
import { RoleBadge } from "@/components/role-badge";
import { useUsers, useCreateUser, useUpdateUser } from "@/lib/api/hooks";
import { ApiError } from "@/lib/api/client";
import { formatRelativeTime } from "@/lib/utils";

export default function AdminPage() {
  const { data, isLoading } = useUsers();
  const updateUser = useUpdateUser();

  return (
    <>
      <PageHeader
        title="User management"
        subtitle="Manage clinician and staff accounts and their roles."
        action={<AddUserDialog />}
      />
      <Card>
        <CardContent className="px-0">
          <Table>
            <TableHeader>
              <TableRow>
                <TableHead>User</TableHead>
                <TableHead>Role</TableHead>
                <TableHead>Status</TableHead>
                <TableHead>Last login</TableHead>
                <TableHead className="text-right">Actions</TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {isLoading &&
                Array.from({ length: 3 }).map((_, i) => (
                  <TableRow key={i}>{Array.from({ length: 5 }).map((__, j) => (
                    <TableCell key={j}><Skeleton className="h-4 w-24" /></TableCell>))}</TableRow>
                ))}
              {!isLoading && data?.items.map((u) => (
                <TableRow key={u.id}>
                  <TableCell>
                    <div className="font-medium">{u.full_name}</div>
                    <div className="text-xs text-muted-foreground">{u.email}</div>
                  </TableCell>
                  <TableCell><RoleBadge role={u.role} /></TableCell>
                  <TableCell>
                    <Badge variant={u.is_active ? "success" : "secondary"}>{u.is_active ? "Active" : "Disabled"}</Badge>
                  </TableCell>
                  <TableCell className="text-sm text-muted-foreground">
                    {u.last_login_at ? formatRelativeTime(u.last_login_at) : "Never"}
                  </TableCell>
                  <TableCell className="text-right">
                    <Button
                      variant="outline" size="sm"
                      onClick={() => updateUser.mutate({ id: u.id, data: { is_active: !u.is_active } },
                        { onSuccess: () => toast.success(u.is_active ? "Account disabled" : "Account enabled") })}
                    >
                      {u.is_active ? "Disable" : "Enable"}
                    </Button>
                  </TableCell>
                </TableRow>
              ))}
            </TableBody>
          </Table>
        </CardContent>
      </Card>
    </>
  );
}

function AddUserDialog() {
  const [open, setOpen] = useState(false);
  const [form, setForm] = useState({ email: "", full_name: "", role: "technician", password: "" });
  const [error, setError] = useState<string | null>(null);
  const create = useCreateUser();

  async function submit() {
    setError(null);
    try {
      await create.mutateAsync(form);
      toast.success("User created");
      setOpen(false);
      setForm({ email: "", full_name: "", role: "technician", password: "" });
    } catch (e) {
      setError(e instanceof ApiError ? e.message : "Could not create user");
    }
  }

  return (
    <Dialog open={open} onOpenChange={setOpen}>
      <DialogTrigger asChild>
        <Button><UserPlus className="size-4" /> Add user</Button>
      </DialogTrigger>
      <DialogContent>
        <h2 className="mb-4 flex items-center gap-2 text-base font-semibold"><ShieldCheck className="size-4 text-primary" /> New account</h2>
        <div className="space-y-3">
          <div className="space-y-1.5"><Label>Full name</Label>
            <Input value={form.full_name} onChange={(e) => setForm({ ...form, full_name: e.target.value })} /></div>
          <div className="space-y-1.5"><Label>Email</Label>
            <Input type="email" value={form.email} onChange={(e) => setForm({ ...form, email: e.target.value })} /></div>
          <div className="space-y-1.5"><Label>Role</Label>
            <select value={form.role} onChange={(e) => setForm({ ...form, role: e.target.value })}
                    className="h-10 w-full rounded-lg border border-border bg-background px-3 text-sm outline-none focus:ring-2 focus:ring-ring">
              <option value="technician">Technician</option>
              <option value="doctor">Doctor</option>
              <option value="admin">Admin</option>
            </select></div>
          <div className="space-y-1.5"><Label>Temporary password</Label>
            <Input type="password" value={form.password} onChange={(e) => setForm({ ...form, password: e.target.value })} /></div>
          {error && <p className="rounded-md bg-destructive/10 px-3 py-2 text-sm text-destructive">{error}</p>}
          <Button className="w-full" onClick={submit} disabled={create.isPending}>Create account</Button>
        </div>
      </DialogContent>
    </Dialog>
  );
}
