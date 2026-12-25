"use client";
import { useEffect, useRef, useState } from "react";
import { Music, VolumeX } from "lucide-react";

const VOLUME = 0.35;

/** Background music. Browsers allow sound only from the first click, tap or key on, so it starts with that; the button turns it off and on. */
export default function MusicButton({ className, quiet }: { className: string; /** the guide is talking */ quiet: boolean }) {
  const audio = useRef<HTMLAudioElement>(null), button = useRef<HTMLButtonElement>(null);
  const hushed = useRef(quiet), later = useRef(false); // later: goes on once the guide is silent and the tab is in front
  const [playing, setPlaying] = useState(false);
  useEffect(() => {
    const a = audio.current!, started = new AbortController(), on = { signal: started.signal };
    a.volume = VOLUME;
    const start = (e: Event) => {
      if (e.composedPath().includes(button.current!)) return started.abort(); // the button decides for itself
      if (hushed.current) return;
      a.play().then(() => started.abort(), () => {}); // refused: try again at the next one
    };
    window.addEventListener("pointerdown", start, on);
    window.addEventListener("keydown", start, on);
    const front = () => {
      if (document.hidden) { later.current ||= !a.paused; a.pause(); } else if (later.current && !hushed.current) { later.current = false; a.play().catch(() => {}); }
    };
    document.addEventListener("visibilitychange", front);
    return () => { started.abort(); document.removeEventListener("visibilitychange", front); a.pause(); };
  }, []);
  useEffect(() => {
    const a = audio.current!;
    hushed.current = quiet;
    if (quiet) { later.current ||= !a.paused; a.pause(); } else if (later.current && !document.hidden) { later.current = false; a.play().catch(() => {}); }
  }, [quiet]);
  const toggle = () => { const a = audio.current!; later.current = false; if (a.paused) a.play().catch(() => {}); else a.pause(); };
  return (
    <>
      <audio ref={audio} src="/music/floating-bells.mp3" loop preload="none" onPlay={() => setPlaying(true)} onPause={() => setPlaying(false)} />
      <button ref={button} type="button" onClick={toggle} aria-pressed={playing} aria-label="Music" title={playing ? "Music on" : "Music off"} className={className}>
        {playing ? <Music size={14} aria-hidden /> : <VolumeX size={14} aria-hidden />}
      </button>
    </>
  );
}
