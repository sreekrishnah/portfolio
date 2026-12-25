"use client";
import dynamic from "next/dynamic";
import { useSyncExternalStore } from "react";
import DesktopNotice from "./ui/DesktopNotice";
import LoadingScreen from "./ui/LoadingScreen";

// everything 3D, three.js included, sits behind this import: phones and tablets never download it
const Journey = dynamic(() => import("./Journey"), { ssr: false, loading: () => <LoadingScreen done={0} /> });

/** Too narrow, or touch only (phones and every tablet). globals.css hides and shows with the same query. */
const NO_VILLAGE = "(max-width: 1023.98px), (hover: none) and (pointer: coarse)";
const watchDevice = (changed: () => void) => {
  const q = window.matchMedia(NO_VILLAGE);
  q.addEventListener("change", changed);
  return () => q.removeEventListener("change", changed);
};

export default function VillagePage() {
  // the server cannot know the device: it sends both screens and CSS shows the right one until this runs
  const desktop = useSyncExternalStore(watchDevice, () => !window.matchMedia(NO_VILLAGE).matches, () => false);
  return (
    <div className="village">
      {desktop ? <Journey /> : <><DesktopNotice /><LoadingScreen done={0} /></>}
    </div>
  );
}
