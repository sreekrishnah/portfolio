"use client";
import { useEffect, useRef, useState, type ReactNode, type RefObject } from "react";
import { Canvas, useFrame } from "@react-three/fiber";
import { PerformanceMonitor } from "@react-three/drei";
import * as THREE from "three";
import type { ZoneId } from "../data/portfolioData";
import { bindNav, home, type Nav } from "./controls";
import { lens, limits, newPose, orbit, roof, sample } from "./journey";
import { NAVY } from "./layout";
import { loadModels, type Models } from "./models";
import Motion from "./Motion";
import Sky from "./Sky";
import Village from "./Village";

const { damp, lerp, smootherstep } = THREE.MathUtils;

interface Props {
  /** Scroll position in stops, written by the page. */
  scroll: RefObject<number>;
  nav: RefObject<Nav>;
  /** The detail panel is open and takes its part of the window. */
  panelOpen: boolean;
  hoveredZone: ZoneId | null;
  onZoneClick: (z: ZoneId) => void;
  onZoneHover: (z: ZoneId | null) => void;
  onProgress: (done: number) => void;
  onReady: () => void;
  onError: () => void;
  /** Laid over the picture. */
  children: ReactNode;
}

/** Follows the scroll position along the journey and adds the visitor's own turn, tilt and zoom. */
function CameraRig({ scroll, nav, panelOpen, onReady }: Pick<Props, "scroll" | "nav" | "panelOpen" | "onReady">) {
  const st = useRef({
    p: scroll.current, open: 1, frames: 0, yaw: 0, pitch: 0, zoom: 0, pose: newPose(), shift: 0,
    // a far jump (a click on a distant district) flies straight there from this picture
    fly: 1, seconds: 2, from: { pos: new THREE.Vector3(), look: new THREE.Vector3(), fov: 24, shift: 0 },
  });
  useFrame(({ camera: c, size, scene }, rawDt) => {
    const camera = c as THREE.PerspectiveCamera, s = st.current, n = nav.current, { pose } = s, dt = Math.min(rawDt, 0.1);
    const follow = (now: number, goal: number, speed: number) => (n.still ? goal : damp(now, goal, speed, dt));
    if (!n.still && s.frames > 0 && Math.abs(scroll.current - s.p) > 1.5) {
      s.from.pos.copy(pose.pos); s.from.look.copy(pose.look); s.from.fov = camera.fov; s.from.shift = s.shift;
      s.p = scroll.current; s.fly = 0;
      n.yaw = s.yaw = s.pitch = s.zoom = 0; home(n);
    }
    // reduced motion: cut from stop to stop instead of flying
    s.p = n.still ? Math.round(scroll.current) : damp(s.p, scroll.current, 5, dt);
    sample(s.p, pose);

    if (!n.dragging) {
      n.yaw += n.vYaw * dt; n.pitch += n.vPitch * dt;
      const slow = Math.exp(-3.5 * dt);
      n.vYaw *= slow; n.vPitch *= slow;
    }
    const m = limits(pose);
    n.pitch = Math.min(m.hi, Math.max(m.lo, n.pitch));
    n.zoom = Math.min(m.far, Math.max(m.near, n.zoom));
    const speed = n.dragging ? 18 : 4.5;
    s.yaw = follow(s.yaw, n.yaw, speed); s.pitch = follow(s.pitch, n.pitch, speed); s.zoom = follow(s.zoom, n.zoom, speed);
    orbit(pose, s);

    s.open = follow(s.open, panelOpen ? 1 : 0, 5);
    pose.panel *= s.open;
    const l = lens(pose, size.width, size.height);
    if (s.fly < 1) {
      if (s.fly === 0) s.seconds = 1.5 + Math.min(1, s.from.pos.distanceTo(pose.pos) / 90);
      s.fly = Math.min(1, s.fly + dt / s.seconds);
      const e = smootherstep(s.fly, 0, 1), arc = Math.sin(Math.PI * e);
      pose.pos.lerpVectors(s.from.pos, pose.pos, e); pose.look.lerpVectors(s.from.look, pose.look, e);
      pose.pos.y = Math.max(pose.pos.y + arc * 7, roof(pose.pos.x, pose.pos.z) * Math.min(1, arc * 4));
      l.fov = lerp(s.from.fov, l.fov, e); l.shift = lerp(s.from.shift, l.shift, e);
    }
    s.shift = l.shift;

    camera.position.copy(pose.pos);
    camera.lookAt(pose.look);
    camera.fov = l.fov;
    camera.setViewOffset(size.width, size.height, l.shift, 0, size.width, size.height); // also updates the projection
    const fog = scene.fog as THREE.Fog, d = pose.pos.distanceTo(pose.look);
    fog.near = 40 + d * 0.85; fog.far = 130 + d * 1.1;
    if (++s.frames === 3) onReady();
  });
  return null;
}

export default function VillageScene({ scroll, nav, panelOpen, hoveredZone, onZoneClick, onZoneHover, onProgress, onReady, onError, children }: Props) {
  const [models, setModels] = useState<Models | null>(null);
  const [dpr, setDpr] = useState(1);
  const stage = useRef<HTMLDivElement>(null);
  useEffect(() => bindNav(stage.current!, nav.current), [nav]);
  useEffect(() => {
    if (!document.createElement("canvas").getContext("webgl2")) return onError(); // no 3D here: say so instead of crashing
    let gone = false;
    loadModels((p) => { if (!gone) onProgress(p); }).then((m) => { if (!gone) setModels(m); }, () => { if (!gone) onError(); });
    return () => { gone = true; };
  }, [onProgress, onError]);

  return (
    <div ref={stage} className="village-stage absolute inset-0" style={hoveredZone ? { cursor: "pointer" } : undefined}>
      {models && (
        <Canvas
          flat
          camera={{ fov: 24, near: 0.4, far: 420 }}
          gl={{ antialias: true, powerPreference: "high-performance" }}
          dpr={dpr}
          role="img"
          aria-label="3D village: a welcome arch, a central plaza and seven districts around it"
        >
          {/* sharper on machines that can afford it, softer on those that cannot */}
          <PerformanceMonitor bounds={() => [38, 55]} factor={0.4} onChange={({ factor }) => setDpr(Math.round((0.7 + 0.8 * factor) * 10) / 10)} />
          <color attach="background" args={[NAVY]} />
          <fog attach="fog" args={[NAVY, 130, 250]} />
          <CameraRig scroll={scroll} nav={nav} panelOpen={panelOpen} onReady={onReady} />
          <Sky />
          <Motion />
          <Village models={models} nav={nav} onPick={onZoneClick} onHover={onZoneHover} hovered={hoveredZone} />
        </Canvas>
      )}
      {children}
    </div>
  );
}
