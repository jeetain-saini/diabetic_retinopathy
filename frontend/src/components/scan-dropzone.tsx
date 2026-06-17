"use client";

import { useCallback } from "react";
import { useDropzone } from "react-dropzone";
import { UploadCloud } from "lucide-react";
import { cn } from "@/lib/utils";

export function ScanDropzone({ onFile }: { onFile: (file: File) => void }) {
  const onDrop = useCallback(
    (accepted: File[]) => {
      if (accepted[0]) onFile(accepted[0]);
    },
    [onFile],
  );

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: { "image/*": [".jpg", ".jpeg", ".png", ".webp"] },
    maxFiles: 1,
    maxSize: 15 * 1024 * 1024,
  });

  return (
    <div
      {...getRootProps()}
      className={cn(
        "flex cursor-pointer flex-col items-center justify-center rounded-xl border-2 border-dashed px-6 py-14 text-center transition-colors",
        isDragActive ? "border-primary bg-primary/5" : "border-border hover:border-primary/60 hover:bg-accent/40",
      )}
    >
      <input {...getInputProps()} />
      <span className="flex size-14 items-center justify-center rounded-2xl bg-primary/10 text-primary">
        <UploadCloud className="size-7" />
      </span>
      <p className="mt-4 text-sm font-medium">
        {isDragActive ? "Drop the fundus image…" : "Drag & drop a retina image, or click to browse"}
      </p>
      <p className="mt-1 text-xs text-muted-foreground">JPG, PNG or WebP · up to 15 MB</p>
    </div>
  );
}
