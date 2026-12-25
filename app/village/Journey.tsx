"use client";
import { useCallback, useEffect, useRef, useState } from "react";
import { useLiveGuide } from "./ai/liveGuide";
import { OVERVIEW_GUIDE, PERSONAL, SECTIONS, type ZoneId } from "./data/portfolioData";
import { home, newNav } from "./scene/controls";
import { LAST, STOPS, restingAt, stopIndex, type Stop } from "./scene/journey";
import VillageScene from "./scene/VillageScene";
import GuideCard from "./ui/GuideCard";
import Icon from "./ui/icons";
import LoadingScreen from "./ui/LoadingScreen";
import MusicButton from "./ui/MusicButton";
import NavDots from "./ui/NavDots";
import ScrollCue from "./ui/ScrollCue";
import SectionCard, { type Step } from "./ui/SectionCard";
import ZoomControls from "./ui/ZoomControls";

const isZone = (s: Stop | null): s is ZoneId => s !== null && s in SECTIONS;
const STOP_NAMES = { overview: "Village overview", gate: "Entrance gate", plaza: "Central plaza", end: "Back to overview" };
const NAMES = STOPS.map((s) => (isZone(s) ? SECTIONS[s].name : STOP_NAMES[s]));
const pill = "flex items-center gap-2 rounded-full border-[1.5px] border-outline bg-navy-deep/90 px-3 py-1.5 text-[11.2px] leading-4 font-medium text-white transition-colors hover:border-peach";

/** The village itself: the scene, and everything laid over it. */
export default function Journey() {
  const scroll = useRef(0), nav = useRef(newNav()), cameBy = useRef<Step>(0);
  const [stop, setStop] = useState(0);
  const [resting, setResting] = useState<Stop | null>("overview");
  const [dismissed, setDismissed] = useState<ZoneId | null>(null);
  const [hoveredZone, setHoveredZone] = useState<ZoneId | null>(null);
  const [done, setDone] = useState(0);
  const [state, setState] = useState<"loading" | "ready" | "failed">("loading");
  const onProgress = useCallback((v: number) => setDone(Math.round(v * 100) / 100), []);
  const onReady = useCallback(() => setState("ready"), []);
  const onError = useCallback(() => setState("failed"), []);

  // page scroll -> position along the journey
  useEffect(() => {
    const read = () => {
      const max = document.documentElement.scrollHeight - window.innerHeight;
      const p = max > 0 ? (window.scrollY / max) * LAST : 0;
      scroll.current = p;
      setStop(Math.round(p));
      const now = restingAt(p);
      setResting(now);
      setDismissed((d) => (d === now ? d : null)); // a closed card comes back on the next visit
    };
    // travelling again: the camera turns back to the journey's own view
    const travel = () => { read(); home(nav.current); };
    // the page is measured in window heights: keep the visitor at the same stop
    const keep = () => window.scrollTo({ top: (scroll.current / LAST) * (document.documentElement.scrollHeight - window.innerHeight), behavior: "instant" });
    read();
    window.addEventListener("scroll", travel, { passive: true });
    window.addEventListener("resize", keep);
    return () => {
      window.removeEventListener("scroll", travel);
      window.removeEventListener("resize", keep);
    };
  }, []);

  const goTo = useCallback((i: number) => {
    const max = document.documentElement.scrollHeight - window.innerHeight;
    // a far stop is reached by one direct flight (see CameraRig), not by racing past all the others
    const far = Math.abs(i - scroll.current) > 1.5;
    home(nav.current);
    cameBy.current = 0;
    window.scrollTo({ top: (i / LAST) * max, behavior: far || nav.current.still ? "instant" : "smooth" });
  }, []);
  const openZone = useCallback((z: ZoneId) => { setDismissed(null); goTo(stopIndex(z)); }, [goTo]);

  const talk = useLiveGuide((section) => {
    if (section === "overview") { goTo(0); return true; }
    if (!Object.hasOwn(SECTIONS, section)) return false;
    openZone(section as ZoneId);
    return true;
  });

  const zone = isZone(resting) ? resting : null, card = zone === dismissed ? null : zone;
  const overview = resting === "overview" || resting === "end";

  return (
    <div style={{ height: `${LAST * 120 + 100}vh` }}>
      <div inert={state !== "ready"}>
      <div className="fixed inset-0 overflow-hidden select-none">
        <VillageScene
          scroll={scroll} nav={nav} panelOpen={!zone || card !== null} hoveredZone={hoveredZone}
          onZoneClick={openZone} onZoneHover={setHoveredZone} onProgress={onProgress} onReady={onReady} onError={onError}
        >
          {/* night falling from the top left corner, as in the design; it carries the header text */}
          <div className="village-dusk" style={{ opacity: overview ? 1 : 0 }} />
        </VillageScene>
      </div>

      <header className="village-header pointer-events-none fixed z-30 transition-opacity duration-500" style={{ opacity: overview ? 1 : 0 }}>
        <p className="text-[1.2em] text-white">Hi, I&apos;m</p>
        <h1 className="mt-[.15em] w-min text-[max(2.65em,25px)] font-bold leading-[.98] tracking-tight text-white">{PERSONAL.name}</h1>
        <p className="mt-[.5em] w-max text-[1.44em] font-semibold text-coral">{PERSONAL.title}</p>
        <p className="mt-[.8em] w-max border-l-4 border-coral pl-[.8em] text-[max(.93em,11.7px)] leading-snug text-white">{PERSONAL.tagline[0]}<br />{PERSONAL.tagline[1]}</p>
        <ul className="mt-[1.2em] flex w-max max-w-[max(180px,calc(18.5*var(--u)))] flex-wrap gap-2">
          {SECTIONS.welcome.blocks[0].pills!.map(({ label, icon }) => (
            <li key={label} className="flex items-center gap-1.5 whitespace-nowrap rounded-full border-[1.5px] border-outline bg-navy-deep/90 px-2.5 py-1.5 text-[max(.74em,10.8px)] leading-none text-white">
              <Icon name={icon} size="1.3em" className={icon === "cloud" ? "text-[#c9b8bd]" : "text-coral"} />
              {label}
            </li>
          ))}
        </ul>
      </header>

      <div className="fixed right-[1.1vw] top-[max(14px,1.8vh)] z-30 flex gap-2">
        <MusicButton className={pill} quiet={talk.state !== "off"} />
        <a href={PERSONAL.github} target="_blank" rel="noreferrer" className={pill}><Icon name="github" size={14} />GitHub</a>
        <a href={PERSONAL.linkedin} target="_blank" rel="noreferrer" className={pill}><Icon name="linkedin" size={14} />LinkedIn ↗</a>
      </div>

      <NavDots labels={NAMES} current={stop} onSelect={goTo} />
      <ZoomControls nav={nav} hint={overview} />
      <ScrollCue show={resting !== "end"} className={`fixed z-30 ${card ? "beside-card" : ""}`} label={`Travel on: ${NAMES[Math.min(stop + 1, LAST)]}`} onClick={() => goTo(Math.min(stop + 1, LAST))} />
      <p className="sr-only" aria-live="polite">{card && `${SECTIONS[card].name}. ${SECTIONS[card].guide}`}</p>
      {card && (
        <SectionCard
          key={card} zone={card} around={[NAMES[stopIndex(card) - 1], NAMES[stopIndex(card) + 1]]} talk={talk} cameBy={cameBy}
          onStep={(step) => { goTo(stopIndex(card) + step); cameBy.current = step; }} onClose={() => setDismissed(card)}
        />
      )}
      {/* not while passing from one district to the next: it would flash up between their cards; but a running chat always shows how to end it */}
      {!card && (zone || talk.state !== "off" || !isZone(STOPS[stop])) && (
        <GuideCard text={zone ? SECTIONS[zone].guide : OVERVIEW_GUIDE} talk={talk} onOpen={zone ? () => setDismissed(null) : undefined} />
      )}
      </div>
      <LoadingScreen done={state === "ready" ? 1 : done} failed={state === "failed"} gone={state === "ready"} />
    </div>
  );
}
