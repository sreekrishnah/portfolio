// The painted faces of the district boards, drawn in the browser so that the letters are the page's own font and stay sharp.
import * as THREE from "three";
import type { ZoneId } from "../data/portfolioData";

type Line = Array<[number, number]>;
const PEACH = "#ffbd94", GOLD = "#ffc655";
const circle = (x: number, y: number, r: number): Line => Array.from({ length: 25 }, (_, i) => [x + Math.cos((i / 24) * Math.PI * 2) * r, y + Math.sin((i / 24) * Math.PI * 2) * r]);
/** Title, two small lines, colour and strokes of the icon (about 0.9 wide, standing on 0). */
const TEXT: Record<ZoneId, [string, string, string, string, Line[]]> = {
  welcome: ["Welcome Camp", "The Beginning of", "My Journey", PEACH, [[[-0.45, 0], [-0.22, 0.27], [-0.13, 0.17], [0.03, 0.46], [0.18, 0.21], [0.27, 0.3], [0.47, 0], [-0.45, 0]]]],
  expertise: ["About & Expertise", "Skills, Tools", "& Focus", PEACH, [[[-0.36, 0.33], [0, 0.48], [0.36, 0.33], [0, 0.18], [-0.36, 0.33]], [[-0.36, 0.2], [0, 0.05], [0.36, 0.2]], [[-0.36, 0.08], [0, -0.07], [0.36, 0.08]]]],
  experience: ["Experience", "Work, Roles", "& Impact", PEACH, [[[-0.38, 0], [0.38, 0], [0.38, 0.34], [-0.38, 0.34], [-0.38, 0]], [[-0.14, 0.34], [-0.14, 0.46], [0.14, 0.46], [0.14, 0.34]], [[-0.38, 0.19], [0.38, 0.19]]]],
  achievements: ["Achievements", "Recognition", "& Milestones", GOLD, [[[-0.2, 0.46], [0.2, 0.46], [0.17, 0.24], [0.06, 0.14], [-0.06, 0.14], [-0.17, 0.24], [-0.2, 0.46]], [[0, 0.14], [0, 0.02]], [[-0.15, 0], [0.15, 0]], [[-0.2, 0.41], [-0.34, 0.39], [-0.3, 0.25], [-0.16, 0.22]], [[0.2, 0.41], [0.34, 0.39], [0.3, 0.25], [0.16, 0.22]]]],
  certifications: ["Certifications", "Credentials", "& Learning", GOLD, [circle(0, 0.3, 0.17), circle(0, 0.3, 0.075), [[-0.1, 0.15], [-0.16, -0.06], [0, 0.03], [0.16, -0.06], [0.1, 0.15]]]],
  projects: ["Projects", "Solutions &", "Case Studies", PEACH, [[[-0.22, 0.4], [-0.42, 0.21], [-0.22, 0.02]], [[0.22, 0.4], [0.42, 0.21], [0.22, 0.02]], [[0.08, 0.46], [-0.08, -0.04]]]],
  contact: ["Contact", "Let's Build", "Together", PEACH, [[[-0.38, 0.2], [0.4, 0.46], [0.12, -0.05], [-0.02, 0.15], [-0.38, 0.2]], [[-0.02, 0.15], [0.4, 0.46]]]],
};

/** The part of the board that is painted, in metres: centre height, width, height. The outline is that of tools/village/models/signs.py. */
export const FACE = { y: 2.06, w: 3.4, h: 2.7 };
const PX = 320; // per metre

export function boardFace(id: ZoneId) {
  const [title, one, two, tone, icon] = TEXT[id];
  const el = document.createElement("canvas");
  el.width = FACE.w * PX; el.height = FACE.h * PX;
  const c = el.getContext("2d")!, t = new THREE.CanvasTexture(el);
  t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8;
  const X = (x: number) => (x + FACE.w / 2) * PX, Y = (y: number) => (FACE.y + FACE.h / 2 - y) * PX;
  const line = (pts: Line) => { c.beginPath(); pts.forEach(([x, y]) => c.lineTo(X(x), Y(y))); };
  const draw = () => {
    c.clearRect(0, 0, el.width, el.height);
    c.lineJoin = c.lineCap = "round"; c.textAlign = "center"; c.textBaseline = "alphabetic";
    const k = 0.05; // the peach frame runs round the navy
    line([[-1.62 + k, 1.36 + k * 0.4], [0, 0.78 + k], [1.62 - k, 1.36 + k * 0.4], [1.62 - k, 3.1], ...[1.08, 0.54, 0, -0.54, -1.08].map((x): [number, number] => [x, 3.1 + 0.24 * (1 - (x / 1.62) ** 2) - k]), [-1.62 + k, 3.1]]);
    c.closePath();
    const g = c.createLinearGradient(0, Y(3.3), 0, Y(0.8));
    g.addColorStop(0, "#1d4076"); g.addColorStop(1, "#0f2347");
    c.fillStyle = g; c.fill();
    c.strokeStyle = PEACH; c.lineWidth = 0.075 * PX; c.stroke();
    c.strokeStyle = tone; c.lineWidth = 0.05 * PX;
    icon.forEach((l) => { line(l.map(([x, y]) => [x * 1.05, 2.62 + y * 1.05])); c.stroke(); });
    c.fillStyle = "#4a6796"; c.fillRect(X(-1.05), Y(1.98), 2.1 * PX, 0.016 * PX);
    const write = (text: string, y: number, size: number, weight: number, width: number, color: string) => {
      const font = (s: number) => `${weight} ${s * PX}px ${getComputedStyle(document.body).fontFamily}`;
      c.font = font(size);
      const w = c.measureText(text).width / PX;
      if (w > width) c.font = font((size * width) / w);
      c.fillStyle = color; c.fillText(text, X(0), Y(y));
    };
    write(title, 2.13, 0.44, 700, 2.86, "#ffffff");
    write(one, 1.64, 0.29, 500, 2.4, "#ffe9d6");
    write(two, 1.3, 0.29, 500, 2, "#ffe9d6");
    t.needsUpdate = true;
  };
  draw();
  // the page's font may still be on its way
  const family = getComputedStyle(document.body).fontFamily;
  Promise.all([500, 700].map((w) => document.fonts.load(`${w} 40px ${family}`))).then(draw, () => {});
  return t;
}
