"use client";
import { useEffect, useRef, useState, type ReactNode, type RefObject } from "react";
import Image from "next/image";
import { ChevronLeft, ChevronRight, ExternalLink, X } from "lucide-react";
import { SECTIONS, type Entry, type Pill, type ZoneId } from "../data/portfolioData";
import type { Talk } from "../ai/liveGuide";
import { GuideFace, guideText } from "./GuideCard";
import Icon, { type IconName } from "./icons";
import ScrollCue from "./ScrollCue";

/** 1 = to the next stop, -1 = to the one before. */
export type Step = -1 | 0 | 1;
interface Props {
  zone: ZoneId;
  /** Names of the stops before and after this one. */
  around: [string, string];
  talk: Talk;
  /** How the visitor came here: the same arrow gets the focus back, so the keyboard can walk the whole village. */
  cameBy: RefObject<Step>;
  onStep: (step: Step) => void;
  onClose: () => void;
}

const ORDER = Object.keys(SECTIONS);
const two = (n: number) => String(n).padStart(2, "0");
const small = "text-[max(.92em,11px)]";
const chip = "flex items-center gap-[.5em] rounded-full border-[1.5px] border-coral/70 bg-coral/10 text-white";
const arrow = "flex h-[max(2.8em,38px)] w-[max(2.8em,38px)] items-center justify-center rounded-full transition-colors";

export default function SectionCard({ zone, around, talk, cameBy, onStep, onClose }: Props) {
  const s = SECTIONS[zone], accent = s.gold ? "text-gold" : "text-coral";
  const back = useRef<HTMLButtonElement>(null), next = useRef<HTMLButtonElement>(null);
  useEffect(() => {
    (cameBy.current > 0 ? next : cameBy.current < 0 ? back : null)?.current?.focus({ preventScroll: true });
    cameBy.current = 0;
  }, [cameBy]);

  return (
    <article aria-labelledby="card-title" className="village-card village-glass @container flex flex-col overflow-hidden rounded-[1.7em]">
      <header className="flex shrink-0 items-center gap-[.9em] border-b border-peach/25 px-[1.6em] py-[.95em]">
        <Icon name={s.icon} size="1.7em" className="text-coral" />
        <h2 id="card-title" className="text-[1.5em] font-semibold leading-tight text-coral">{s.name}</h2>
        <p className="ml-auto whitespace-nowrap text-[1.25em] text-slate-300" aria-label={`Section ${ORDER.indexOf(zone) + 1} of ${ORDER.length}`}>
          <span className="font-semibold text-white">{two(ORDER.indexOf(zone) + 1)}</span> / {two(ORDER.length)}
        </p>
        <button type="button" onClick={onClose} aria-label="Close details" title="Close" className="-mr-[.4em] flex h-[max(2em,28px)] w-[max(2em,28px)] items-center justify-center rounded-full text-slate-200 transition-colors hover:bg-white/10 hover:text-white">
          <X size="1.4em" aria-hidden />
        </button>
      </header>

      <Scroller label={`${s.name} details`}>
        <div className="flex items-center gap-[1.4em]">
          <Picture zone={zone} icon={s.icon} accent={accent} />
          <div className="min-w-0 border-l border-peach/30 py-[.3em] pl-[1.4em]">
            <p className="text-[1.15em] text-slate-100">{s.lead}</p>
            <h3 className="text-[4.7cqw] font-bold leading-[1.15] tracking-tight text-white">{s.heading}</h3>
            <p className="mt-[.2em] text-[1.4em] font-semibold leading-tight text-coral">{s.subheading}</p>
          </div>
        </div>
        <p className="text-[1.08em] leading-[1.5] text-slate-100">{s.paragraph}</p>
        <div className="flex flex-col gap-[1.5em] border-t border-peach/20 pt-[1.1em]">
          {s.blocks.map((b) => (
            <section key={b.title} aria-label={b.title}>
              <h4 className="flex items-center gap-[.7em] text-[1.2em] font-semibold text-white"><Icon name={b.icon} size="1.25em" />{b.title}</h4>
              {b.pills && <Pills pills={b.pills} />}
              {b.entries && <ul className="mt-[.8em] flex flex-col gap-[.7em]">{b.entries.map((e) => <li key={e.title}><Row entry={e} accent={accent} /></li>)}</ul>}
            </section>
          ))}
        </div>
        <ul className="grid grid-cols-3 divide-x divide-peach/25 rounded-[1.2em] border border-peach/35 py-[1em]">
          {s.strip.map((x) => (
            <li key={x.word} className="flex flex-col items-center gap-[.4em] px-[.6em] text-center @[500px]:flex-row @[500px]:gap-[.8em] @[500px]:pl-[1em] @[500px]:text-left">
              <Icon name={x.icon} size="2em" className={accent} />
              <span className="min-w-0 leading-tight">
                <span className="block text-[1.12em] font-semibold text-white">{x.word}</span>
                <span className={`mt-[.15em] block text-slate-200 ${small}`}>{x.caption}</span>
              </span>
            </li>
          ))}
        </ul>
      </Scroller>

      <footer className="mx-[1.6em] mb-[1.4em] mt-[.4em] flex shrink-0 items-center gap-[1.3em] rounded-[1.2em] border border-peach/35 bg-navy/70 px-[1.1em] py-[.8em]">
        <GuideFace talk={talk} />
        <div className="min-w-0 flex-1">
          <h3 className="text-[1.2em] font-semibold text-coral">Village Guide</h3>
          <p className="mt-[.1em] text-[max(1em,12px)] leading-snug text-white" aria-live="polite">{guideText(talk, s.guide)}</p>
        </div>
        <div className="flex shrink-0 gap-[.6em]">
          <button ref={back} type="button" onClick={() => onStep(-1)} aria-label={`Previous stop: ${around[0]}`} title={around[0]} className={`${arrow} border-[1.5px] border-coral/70 bg-navy-deep text-coral hover:bg-coral/20`}><ChevronLeft size="1.5em" aria-hidden /></button>
          <button ref={next} type="button" onClick={() => onStep(1)} aria-label={`Next stop: ${around[1]}`} title={around[1]} className={`${arrow} bg-coral text-navy-deep hover:bg-peach`}><ChevronRight size="1.5em" aria-hidden /></button>
        </div>
      </footer>
    </article>
  );
}

/** Middle of the card: scrolls when its content is taller, with a soft edge and running arrows where more is hidden. */
function Scroller({ label, children }: { label: string; children: ReactNode }) {
  const box = useRef<HTMLDivElement>(null);
  const [hidden, setHidden] = useState({ above: false, below: false });
  const measure = () => {
    const e = box.current;
    if (!e) return; // the observer may report once more while the card is leaving
    const above = e.scrollTop > 2, below = e.scrollHeight - e.clientHeight - e.scrollTop > 2;
    setHidden((h) => (h.above === above && h.below === below ? h : { above, below }));
  };
  useEffect(() => {
    const seen = new ResizeObserver(measure);
    seen.observe(box.current!);
    seen.observe(box.current!.firstElementChild!);
    return () => seen.disconnect();
  }, []);
  const scrolls = hidden.above || hidden.below;
  return (
    <div className="relative flex min-h-0 flex-1 flex-col">
      <div
        ref={box}
        onScroll={measure}
        role="region"
        aria-label={label}
        tabIndex={scrolls ? 0 : undefined}
        data-above={hidden.above}
        data-below={hidden.below}
        className="village-scroller min-h-0 flex-1 overflow-y-auto"
      >
        <div className="village-rise flex min-h-full flex-col justify-between gap-[1.3em] px-[1.6em] py-[1.3em]">{children}</div>
      </div>
      <ScrollCue show={hidden.below} className="in-card absolute" label="Show more" onClick={() => box.current!.scrollBy({ top: box.current!.clientHeight * 0.7, behavior: "smooth" })} />
    </div>
  );
}

function Picture({ zone, icon, accent }: { zone: ZoneId; icon: IconName; accent: string }) {
  const [missing, setMissing] = useState(false);
  return (
    <div className="flex h-[8em] w-[8em] shrink-0 items-center justify-center overflow-hidden rounded-full border-[1.5px] border-peach/40 bg-navy-deep">
      {missing ? <Icon name={icon} size="3.6em" className={accent} /> : <Image src={`/village/thumbs/${zone}.webp`} alt="" width={256} height={256} unoptimized onError={() => setMissing(true)} className="h-full w-full object-contain" />}
    </div>
  );
}

function Pills({ pills }: { pills: Pill[] }) {
  const few = pills.length < 4; // the three focus areas share the row, a longer list wraps
  return (
    <ul className={`mt-[.8em] flex flex-wrap ${few ? "justify-between gap-[.7em]" : "gap-[.55em]"}`}>
      {pills.map((p) => (
        <li key={p.label} className={`${chip} whitespace-nowrap ${few ? "min-w-[30%] justify-center px-[.9em] py-[.65em] font-medium" : `px-[.8em] py-[.4em] ${small}`}`}>
          <Icon name={p.icon} size={few ? "1.5em" : "1.15em"} className="text-coral" />{p.label}
        </li>
      ))}
    </ul>
  );
}

const out = { target: "_blank", rel: "noreferrer" };
function Row({ entry: e, accent }: { entry: Entry; accent: string }) {
  const look = "flex items-start gap-[.9em] rounded-[1em] border border-peach/25 bg-white/[.04] p-[.8em]";
  const body = (
    <>
      {e.image
        ? <Image src={e.image} alt="" width={320} height={200} unoptimized className="h-[4.4em] w-[6.6em] shrink-0 rounded-[.6em] border border-peach/30 object-cover object-top" />
        : <span className={`flex h-[2.7em] w-[2.7em] shrink-0 items-center justify-center rounded-full border border-peach/35 bg-navy-deep ${accent}`}><Icon name={e.icon} size="1.4em" /></span>}
      <span className="block min-w-0 flex-1">
        <span className="flex flex-wrap items-baseline justify-between gap-x-[1em]">
          <strong className="text-[1.1em] font-semibold leading-snug text-white">{e.title}</strong>
          {e.date && <span className={`whitespace-nowrap text-slate-300 ${small}`}>{e.date}</span>}
        </span>
        {e.meta && <span className={`block break-words font-medium text-coral ${small}`}>{e.meta}</span>}
        {e.text && <span className={`mt-[.25em] block leading-normal text-slate-200 ${small}`}>{e.text}</span>}
        {(e.live || e.code) && (
          <span className="mt-[.6em] flex flex-wrap gap-[.6em]">
            {e.live && <a href={e.live} {...out} aria-label={`Live demo of ${e.title}`} className={`${chip} px-[.9em] py-[.3em] hover:bg-coral hover:text-navy-deep ${small}`}><ExternalLink size="1.1em" aria-hidden />Live demo</a>}
            {e.code && <a href={e.code} {...out} aria-label={`Source code of ${e.title}`} className={`${chip} px-[.9em] py-[.3em] hover:bg-coral hover:text-navy-deep ${small}`}><Icon name="code" size="1.1em" />Source code</a>}
          </span>
        )}
      </span>
      {e.href && <ExternalLink size="1.2em" className="shrink-0 self-center text-coral" aria-hidden />}
    </>
  );
  if (!e.href) return <div className={look}>{body}</div>;
  return <a href={e.href} {...(e.href.startsWith("http") ? out : {})} className={`${look} transition-colors hover:border-coral hover:bg-coral/15`}>{body}</a>;
}
