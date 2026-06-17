"use client";

import Link from "next/link";
import { motion } from "framer-motion";
import { Eye, MailQuestion } from "lucide-react";
import { Button } from "@/components/ui/button";

export default function ForgotPasswordPage() {
  return (
    <div className="flex min-h-screen items-center justify-center bg-background px-4">
      <motion.div
        initial={{ opacity: 0, y: 16 }}
        animate={{ opacity: 1, y: 0 }}
        className="w-full max-w-md rounded-2xl border border-border bg-card p-8 text-center shadow-2xl"
      >
        <span className="mx-auto mb-4 flex size-12 items-center justify-center rounded-xl bg-primary/10 text-primary">
          <MailQuestion className="size-6" />
        </span>
        <h1 className="text-xl font-semibold">Reset your password</h1>
        <p className="mt-2 text-sm text-muted-foreground">
          Password reset is coordinated by your system administrator. Contact your
          RetinaIQ admin to have your credentials reissued. (Self-service reset is
          on the roadmap.)
        </p>
        <Button asChild variant="outline" className="mt-6">
          <Link href="/login">
            <Eye className="size-4" /> Back to sign in
          </Link>
        </Button>
      </motion.div>
    </div>
  );
}
