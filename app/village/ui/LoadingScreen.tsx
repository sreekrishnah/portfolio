import { Box, Check, Layers, Sparkles, TreePine } from "lucide-react";
import { PERSONAL } from "../data/portfolioData";

/** Each step ticks off when the real loading passes it; the last waits for the first drawn picture. */
const STEPS = [
  { Icon: TreePine, label: ["Preparing", "Environment"], at: 0.1 },
  { Icon: Layers, label: ["Loading", "Districts"], at: 0.75 },
  { Icon: Box, label: ["Setting Up", "Experiences"], at: 0.99 },
  { Icon: Sparkles, label: ["Almost", "There"], at: 1 },
];

/** Covers the page until the first picture of the village is drawn. */
export default function LoadingScreen({ done, failed = false, gone = false }: { done: number; failed?: boolean; gone?: boolean }) {
  // everything received is not yet everything shown: 100 is kept for the moment the village is ready
  const progress = gone ? 1 : Math.min(done, 0.99), percent = Math.round(progress * 100);
  const current = STEPS.findIndex((s) => progress < s.at);
  return (
    <div className={`village-loading${gone ? " gone" : ""}`} aria-hidden={gone}>
      <div className="village-loading-title">
        <svg viewBox="0 0 110 58" className="mx-auto w-[5.6em]" fill="none" stroke="var(--color-peach)" strokeWidth="4.5" strokeLinejoin="round" aria-hidden>
          <path d="M4 54 27 22 38 36 55 5 73 37 83 22 106 54Z" /><path d="M41 54 55 28 69 54M46 22 55 30 64 22" strokeWidth="3" />
        </svg>
        <p className="mt-[.35em] text-[2.75em] font-bold leading-tight tracking-tight">{PERSONAL.name}</p>
        <p className="village-loading-sub">Portfolio Village</p>
      </div>
      <div className="village-loading-foot">
        {failed ? (
          <div role="alert" className="flex flex-col items-center gap-4 text-[max(1em,15px)]">
            <p>The village could not be loaded.</p>
            <button type="button" onClick={() => window.location.reload()} className="rounded-full border-[1.5px] border-peach bg-navy-deep px-6 py-2.5 font-medium hover:border-white">Try again</button>
          </div>
        ) : (
          <>
            <div className="flex items-baseline justify-between text-[max(1.15em,14px)]">
              <p>Building the village…</p>
              <p className="text-[1.25em] font-semibold tabular-nums text-coral">{percent}%</p>
            </div>
            <div role="progressbar" aria-label="Building the village" aria-valuenow={percent} aria-valuemin={0} aria-valuemax={100} className="mt-[.5em] h-[max(.9em,10px)] overflow-hidden rounded-full bg-white/15">
              <div className="village-loading-bar" style={{ width: `${percent}%` }} />
            </div>
            <ol className="mt-[1.5em] flex justify-between">
              {STEPS.map(({ Icon, label, at }, i) => (
                <li key={label[0]} data-state={progress >= at ? "done" : i === current ? "now" : "next"} className="village-loading-step">
                  <span className="village-loading-icon">
                    <Icon size="1.9em" strokeWidth={1.9} aria-hidden />
                    <Check className="village-loading-check" size="1.35em" strokeWidth={3.4} aria-label="done" aria-hidden={progress < at} />
                  </span>
                  <span className="mt-[.6em] text-center text-[max(.98em,12px)] leading-tight">{label[0]}<br />{label[1]}</span>
                </li>
              ))}
            </ol>
          </>
        )}
      </div>
    </div>
  );
}
