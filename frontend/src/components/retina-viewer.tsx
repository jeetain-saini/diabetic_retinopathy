"use client";

import { useState } from "react";
import { Maximize2, ZoomIn, ZoomOut } from "lucide-react";
import { Dialog, DialogContent, DialogTrigger } from "@/components/ui/dialog";
import { Button } from "@/components/ui/button";

export function RetinaViewer({ src, alt = "Retina fundus image" }: { src: string; alt?: string }) {
  const [zoom, setZoom] = useState(1);

  return (
    <div className="group relative overflow-hidden rounded-xl border border-border bg-black">
      {/* eslint-disable-next-line @next/next/no-img-element */}
      <img src={src} alt={alt} className="aspect-square w-full object-cover" />
      <Dialog>
        <DialogTrigger asChild>
          <Button
            variant="secondary"
            size="icon"
            className="absolute right-3 top-3 opacity-0 transition group-hover:opacity-100"
            aria-label="Fullscreen"
          >
            <Maximize2 className="size-4" />
          </Button>
        </DialogTrigger>
        <DialogContent className="max-w-4xl" hideClose>
          <div className="space-y-3">
            <div className="relative max-h-[70vh] overflow-auto rounded-lg bg-black">
              {/* eslint-disable-next-line @next/next/no-img-element */}
              <img
                src={src}
                alt={alt}
                style={{ transform: `scale(${zoom})`, transformOrigin: "center" }}
                className="mx-auto transition-transform"
              />
            </div>
            <div className="flex items-center justify-center gap-2">
              <Button variant="outline" size="icon" onClick={() => setZoom((z) => Math.max(1, z - 0.25))}>
                <ZoomOut className="size-4" />
              </Button>
              <span className="w-14 text-center text-sm tabular-nums">{Math.round(zoom * 100)}%</span>
              <Button variant="outline" size="icon" onClick={() => setZoom((z) => Math.min(4, z + 0.25))}>
                <ZoomIn className="size-4" />
              </Button>
            </div>
          </div>
        </DialogContent>
      </Dialog>
    </div>
  );
}
