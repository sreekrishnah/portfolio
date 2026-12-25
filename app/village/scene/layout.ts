// The measured plan of the village (written by tools/village/layout.py) and what the bake exports, both in world metres.
import type { ZoneId } from "../data/portfolioData";
import anchorsJson from "./anchors.json";
import layoutJson from "./layout.json";

export type V2 = [number, number];
export type V3 = [number, number, number];
type Pad = { x: number; z: number; r: number };
type Layout = {
  cam: { fov: number; pitch: number; dist: number; x: number };
  plaza: Pad; pads: Record<ZoneId, Pad>; gate: V2;
  /** x, z, height (rocks: width) */
  pines: V3[]; rocks: V3[]; autumn: V3[]; lamps: V3[];
  shrubs: Array<[number, number, number, string]>;
  /** x, z */
  signs: Record<ZoneId, V2>;
  /** x, z, yaw */
  cottages: V3[];
  rivers: Array<{ w: number; pts: V2[] }>; pool: V2[]; waterfall: V2;
};
type Anchors = { groups: string[]; parts: Record<string, { at: V3; ry?: number }>; anchors: Record<string, V3>; lamps: V3[] };

export const LAYOUT = layoutJson as unknown as Layout;
export const BAKED = anchorsJson as unknown as Anchors;
export const { cam: CAM, plaza: PLAZA, pads: PADS, gate: GATE } = LAYOUT;
export const ZONES = Object.keys(PADS) as ZoneId[];
/** Where the timber board of each district stands. */
export const BOARDS = ZONES.map((id) => ({ id, at: [LAYOUT.signs[id][0], 0, LAYOUT.signs[id][1]] as V3 }));
/** Night, fog and page: the same as --color-navy. */
export const NAVY = "#152a48";
/** Aspect ratio of the reference picture. */
export const DESIGN_ASPECT = 1672 / 941;

/** Repeatable random numbers. */
export function rng(seed: number) {
  return () => {
    seed = (seed + 0x6d2b79f5) | 0;
    let t = Math.imul(seed ^ (seed >>> 15), 1 | seed);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}
