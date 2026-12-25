"use client";
import type { RefObject } from "react";
import { Minus, Plus, RotateCcw } from "lucide-react";
import { home, zoomBy, type Nav } from "../scene/controls";

/** Visible twins of the pinch, + / - and 0 keys. */
export default function ZoomControls({ nav, hint }: { nav: RefObject<Nav>; hint: boolean }) {
  const buttons = [
    { name: "Zoom in", Icon: Plus, act: () => zoomBy(nav.current, 1) },
    { name: "Zoom out", Icon: Minus, act: () => zoomBy(nav.current, -1) },
    { name: "Reset view", Icon: RotateCcw, act: () => home(nav.current) },
  ];
  return (
    <div className="village-zoom fixed z-30 flex items-end gap-3">
      <div role="group" aria-label="View" className="flex flex-col overflow-hidden rounded-xl border-[1.5px] border-peach bg-navy-deep/95">
        {buttons.map(({ name, Icon, act }) => (
          <button key={name} type="button" onClick={act} aria-label={name} title={name} className="flex h-9 w-9 items-center justify-center text-white transition-colors hover:bg-coral hover:text-navy-deep">
            <Icon size={17} aria-hidden />
          </button>
        ))}
      </div>
      <p className="rounded-lg bg-navy-deep/85 px-2.5 py-1.5 text-[10.8px] text-slate-100 transition-opacity duration-500" style={{ opacity: hint ? 1 : 0 }} aria-hidden={!hint}>
        Scroll to travel · Drag to look around · Ctrl + scroll to zoom
      </p>
    </div>
  );
}
