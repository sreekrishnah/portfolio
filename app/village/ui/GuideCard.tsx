"use client";
import Image from "next/image";
import { Flame, Mic, PhoneOff } from "lucide-react";
import type { Talk } from "../ai/liveGuide";

const STATUS = { off: "", connecting: "Connecting to my AI voice… What you say is sent to Google Gemini.", listening: "I am listening…", speaking: "Speaking…" };
const NOTE = "Starts a voice chat with my AI version. It uses your microphone; your voice is sent to Google Gemini.";

/** What the guide shows under its name: the state of the chat, a problem, or its normal text. */
export const guideText = (talk: Talk, text: string) => STATUS[talk.state] || talk.problem || text;

/** The guide's face in a section card: a click starts or ends the voice chat. */
export function GuideFace({ talk }: { talk: Talk }) {
  const on = talk.state !== "off", Sign = on ? PhoneOff : Mic;
  return (
    <button type="button" onClick={on ? talk.stop : talk.start} aria-label={on ? "End the voice chat" : "Talk to the guide"} title={on ? "End the chat" : NOTE} data-talk={talk.state} className="village-guide-face">
      <Image src="/guide/face.webp" alt="" width={192} height={192} unoptimized draggable={false} />
      <span className="village-guide-sign"><Sign size={10} aria-hidden /></span>
    </button>
  );
}

/** Bottom right card of the overview, gate and plaza. onOpen brings back a section card that was closed. */
export default function GuideCard({ text, talk, onOpen }: { text: string; talk: Talk; onOpen?: () => void }) {
  const on = talk.state !== "off", Sign = on ? PhoneOff : Mic;
  return (
    <aside aria-labelledby="guide-title" className="village-guide village-glass" data-talk={talk.state}>
      <Image src="/guide/guide.webp" alt="" width={378} height={481} unoptimized draggable={false} className="village-guide-bust" />
      <h2 id="guide-title" className="flex items-center gap-1 text-[13.5px] font-bold leading-tight text-white"><Flame size={15} className="fill-gold text-coral" aria-hidden />Village Guide</h2>
      <p className="mt-1 text-[10.8px] leading-[1.42] text-slate-100" aria-live="polite">{guideText(talk, text)}</p>
      <div className="mt-1.5 flex flex-wrap gap-1.5">
        <button type="button" onClick={on ? talk.stop : talk.start} title={on ? undefined : NOTE} className={`village-guide-button ${on ? "" : "talk"}`}><Sign size={11} aria-hidden />{on ? "End chat" : "Talk to me"}</button>
        {onOpen && <button type="button" onClick={onOpen} className="village-guide-button">Show details</button>}
      </div>
    </aside>
  );
}
