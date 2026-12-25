// Mouse, trackpad and keyboard: turning round and zooming. Only writes numbers; the camera rig in VillageScene follows them.
import type { Look } from "./journey";

/** Where the visitor wants to look (targets), the glide left over from a drag, and how far the last press moved in pixels. */
export type Nav = Look & { vYaw: number; vPitch: number; dragging: boolean; moved: number; still: boolean };
export const newNav = (): Nav => ({ yaw: 0, pitch: 0, zoom: 0, vYaw: 0, vPitch: 0, dragging: false, moved: 0, still: false });

const TURN = Math.PI * 2;
/** Back to the journey's own view, the short way round. */
export function home(nav: Nav) {
  nav.yaw = Math.round(nav.yaw / TURN) * TURN;
  nav.pitch = nav.zoom = nav.vYaw = nav.vPitch = 0;
}
/** steps > 0 comes closer. */
export const zoomBy = (nav: Nav, steps: number) => { nav.zoom -= steps * 0.25; };

export function bindNav(el: HTMLElement, nav: Nav) {
  const stop = new AbortController(), on = { signal: stop.signal }, active = { signal: stop.signal, passive: false };
  const motion = window.matchMedia("(prefers-reduced-motion: reduce)");
  const setStill = () => { nav.still = motion.matches; };
  setStill();
  motion.addEventListener("change", setStill, on);

  const ui = (e: Event) => e.target instanceof Element && e.target.closest("a, button, input, textarea, select") !== null;
  let id = -1, x = 0, y = 0, at = 0;
  el.addEventListener("pointerdown", (e) => {
    if (e.button !== 0 || !e.isPrimary || ui(e)) return;
    id = e.pointerId; x = e.clientX; y = e.clientY; at = e.timeStamp;
    nav.moved = nav.vYaw = nav.vPitch = 0;
  }, on);
  window.addEventListener("pointermove", (e) => {
    if (e.pointerId !== id) return;
    const dx = e.clientX - x, dy = e.clientY - y, dt = Math.max(1, e.timeStamp - at) / 1000;
    x = e.clientX; y = e.clientY; at = e.timeStamp;
    nav.moved += Math.abs(dx) + Math.abs(dy);
    if (nav.moved < 6) return;
    nav.dragging = true;
    el.classList.add("dragging");
    const turn = -dx * 0.005, tilt = dy * 0.004;
    nav.yaw += turn; nav.pitch += tilt;
    nav.vYaw += (turn / dt - nav.vYaw) * 0.4; nav.vPitch += (tilt / dt - nav.vPitch) * 0.4;
  }, on);
  const end = (e: PointerEvent) => {
    if (e.pointerId !== id) return;
    id = -1;
    nav.dragging = false;
    el.classList.remove("dragging");
    if (nav.still || e.timeStamp - at > 80) nav.vYaw = nav.vPitch = 0; // held still before letting go: no glide
  };
  window.addEventListener("pointerup", end, on);
  window.addEventListener("pointercancel", end, on);

  // Trackpad pinches arrive as Ctrl+wheel. Without Ctrl the wheel belongs to the page: it moves the journey.
  el.addEventListener("wheel", (e) => {
    if (!e.ctrlKey) return;
    e.preventDefault();
    const px = e.deltaMode === 1 ? e.deltaY * 16 : e.deltaY;
    nav.zoom += Math.max(-25, Math.min(25, px)) * 0.01;
  }, active);
  // Safari sends its own pinch events instead
  let from = 0;
  el.addEventListener("gesturestart", (e) => { e.preventDefault(); from = nav.zoom; }, active);
  el.addEventListener("gesturechange", (e) => { e.preventDefault(); nav.zoom = from - Math.log((e as Event & { scale: number }).scale); }, active);
  el.addEventListener("dblclick", (e) => { if (!ui(e)) zoomBy(nav, 2); }, on);

  window.addEventListener("keydown", (e) => {
    if (e.ctrlKey || e.metaKey || e.altKey || (e.target instanceof Element && e.target.closest("input, textarea, select"))) return;
    if (e.key === "ArrowLeft") nav.yaw -= 0.26;
    else if (e.key === "ArrowRight") nav.yaw += 0.26;
    else if (e.key === "ArrowUp" && e.shiftKey) nav.pitch += 0.12;
    else if (e.key === "ArrowDown" && e.shiftKey) nav.pitch -= 0.12;
    else if (e.key === "+" || e.key === "=") zoomBy(nav, 1);
    else if (e.key === "-" || e.key === "_") zoomBy(nav, -1);
    else if (e.key === "0") home(nav);
    else return; // plain up / down keep scrolling the journey
    e.preventDefault();
  }, on);
  return () => stop.abort();
}
