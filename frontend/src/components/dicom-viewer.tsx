"use client";

import * as React from "react";
import {
  ZoomIn, ZoomOut, Maximize2, Minimize2, Contrast, Sun, Grid3x3, RotateCcw, Square,
} from "lucide-react";
import { cn } from "@/lib/utils";

type Tool = { brightness: number; contrast: number; invert: boolean; grid: boolean };
const DEFAULT: Tool = { brightness: 100, contrast: 100, invert: false, grid: false };

export function DicomViewer({ src, alt = "Fundus image" }: { src: string; alt?: string }) {
  const [zoom, setZoom] = React.useState(1);
  const [pan, setPan] = React.useState({ x: 0, y: 0 });
  const [tool, setTool] = React.useState<Tool>(DEFAULT);
  const [fs, setFs] = React.useState(false);
  const drag = React.useRef<{ x: number; y: number } | null>(null);

  const reset = () => { setZoom(1); setPan({ x: 0, y: 0 }); setTool(DEFAULT); };

  const onWheel = (e: React.WheelEvent) => {
    e.preventDefault();
    setZoom((z) => Math.min(6, Math.max(1, z - e.deltaY * 0.0015)));
  };
  const onDown = (e: React.MouseEvent) => { drag.current = { x: e.clientX - pan.x, y: e.clientY - pan.y }; };
  const onMove = (e: React.MouseEvent) => {
    if (!drag.current) return;
    setPan({ x: e.clientX - drag.current.x, y: e.clientY - drag.current.y });
  };
  const onUp = () => { drag.current = null; };

  const filter = `brightness(${tool.brightness}%) contrast(${tool.contrast}%) ${tool.invert ? "invert(1)" : ""}`;

  return (
    <div className={cn("flex flex-col overflow-hidden rounded-lg border border-border bg-card", fs && "fixed inset-0 z-50 rounded-none")}>
      {/* Toolbar */}
      <div className="flex items-center gap-1 border-b border-border bg-secondary/40 px-2 py-1.5">
        <ToolButton label="Zoom in" onClick={() => setZoom((z) => Math.min(6, z + 0.25))}><ZoomIn className="size-4" /></ToolButton>
        <ToolButton label="Zoom out" onClick={() => setZoom((z) => Math.max(1, z - 0.25))}><ZoomOut className="size-4" /></ToolButton>
        <span className="w-12 text-center font-mono text-xs tabular-nums text-muted-foreground">{Math.round(zoom * 100)}%</span>
        <Divider />
        <ToolButton label="Invert" active={tool.invert} onClick={() => setTool((t) => ({ ...t, invert: !t.invert }))}><Square className="size-4" /></ToolButton>
        <ToolButton label="Grid" active={tool.grid} onClick={() => setTool((t) => ({ ...t, grid: !t.grid }))}><Grid3x3 className="size-4" /></ToolButton>
        <ToolButton label="Reset" onClick={reset}><RotateCcw className="size-4" /></ToolButton>
        <Divider />
        <div className="flex items-center gap-1.5 px-1" title="Brightness">
          <Sun className="size-3.5 text-muted-foreground" />
          <input type="range" min={40} max={180} value={tool.brightness} className="h-1 w-16 accent-[var(--primary)]"
                 onChange={(e) => setTool((t) => ({ ...t, brightness: +e.target.value }))} />
        </div>
        <div className="flex items-center gap-1.5 px-1" title="Contrast">
          <Contrast className="size-3.5 text-muted-foreground" />
          <input type="range" min={40} max={220} value={tool.contrast} className="h-1 w-16 accent-[var(--primary)]"
                 onChange={(e) => setTool((t) => ({ ...t, contrast: +e.target.value }))} />
        </div>
        <ToolButton label="Fullscreen" className="ml-auto" onClick={() => setFs((v) => !v)}>
          {fs ? <Minimize2 className="size-4" /> : <Maximize2 className="size-4" />}
        </ToolButton>
      </div>

      {/* Canvas */}
      <div
        className={cn("relative select-none overflow-hidden bg-black", fs ? "flex-1" : "aspect-square")}
        onWheel={onWheel}
        onMouseDown={onDown}
        onMouseMove={onMove}
        onMouseUp={onUp}
        onMouseLeave={onUp}
        style={{ cursor: drag.current ? "grabbing" : zoom > 1 ? "grab" : "default" }}
      >
        {/* eslint-disable-next-line @next/next/no-img-element */}
        <img
          src={src}
          alt={alt}
          draggable={false}
          className="absolute left-1/2 top-1/2 h-full w-full object-contain"
          style={{
            transform: `translate(-50%, -50%) translate(${pan.x}px, ${pan.y}px) scale(${zoom})`,
            filter,
          }}
        />
        {tool.grid && (
          <div className="pointer-events-none absolute inset-0"
               style={{
                 backgroundImage:
                   "linear-gradient(color-mix(in srgb, var(--primary) 35%, transparent) 1px, transparent 1px), linear-gradient(90deg, color-mix(in srgb, var(--primary) 35%, transparent) 1px, transparent 1px)",
                 backgroundSize: "10% 10%",
               }} />
        )}
        {/* DICOM-style corner overlays */}
        <div className="pointer-events-none absolute left-2 top-2 font-mono text-[10px] leading-tight text-white/70">
          RetinaIQ · FUNDUS<br />ZOOM {Math.round(zoom * 100)}%
        </div>
        <div className="pointer-events-none absolute bottom-2 right-2 font-mono text-[10px] text-white/70">
          W {tool.brightness} / C {tool.contrast}
        </div>
      </div>
    </div>
  );
}

function ToolButton({ children, label, onClick, active, className }: {
  children: React.ReactNode; label: string; onClick: () => void; active?: boolean; className?: string;
}) {
  return (
    <button
      title={label}
      aria-label={label}
      onClick={onClick}
      className={cn(
        "flex size-7 items-center justify-center rounded-md transition-colors hover:bg-accent hover:text-accent-foreground",
        active && "bg-primary/15 text-primary",
        className,
      )}
    >
      {children}
    </button>
  );
}

function Divider() {
  return <span className="mx-0.5 h-5 w-px bg-border" />;
}
