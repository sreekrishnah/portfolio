import { Github, Linkedin, Mail, Monitor } from "lucide-react";
import { PERSONAL } from "../data/portfolioData";

const link = "village-notice-glass flex items-center justify-center gap-2.5 whitespace-nowrap rounded-full px-6 py-3 text-[15px] font-medium text-white transition-colors";

/** What phones and tablets get instead of the 3D village; nothing of the scene is downloaded for it. */
export default function DesktopNotice() {
  return (
    <section aria-labelledby="notice-name" className="village-notice">
      <div className="village-notice-panel">
        <div className="village-notice-sky" aria-hidden>
          <svg viewBox="0 0 1200 200" preserveAspectRatio="none">
            <path fill="#2a2f5e" d="M0 96 60 62l58 40 70-46 74 56 90-22 96 34 120-30 110 34 124-40 96 36 88-58 72 44 62-32 80 26v96H0Z" />
            <path fill="#18294f" d="M0 128l96-34 84 40 110-26 130 34 150-28 140 32 130-36 120 30 110-44 130 42v62H0Z" />
          </svg>
        </div>
        <p className="text-lg text-slate-100 sm:text-xl">Hi, I&apos;m</p>
        <h1 id="notice-name" className="mt-2 text-[clamp(29px,8vw,48px)] font-bold leading-tight tracking-tight text-white">{PERSONAL.name}</h1>
        <p className="mt-2 text-xl font-semibold text-coral sm:text-2xl">{PERSONAL.title}</p>
        <p className="mt-4 text-[15px] leading-relaxed text-slate-100 sm:text-lg">{PERSONAL.tagline[0]} <br className="hidden sm:block" />{PERSONAL.tagline[1]}</p>
        <div className="village-notice-glass mt-8 w-full max-w-[600px] rounded-[24px] px-4 py-8 sm:px-10">
          <Monitor size={52} strokeWidth={1.8} className="mx-auto text-peach" aria-hidden />
          <h2 className="mt-4 text-[21px] font-bold text-white sm:text-[28px]">Please visit on a desktop</h2>
          <p className="mt-3 text-[15px] leading-relaxed text-slate-100 sm:text-[17px]">My portfolio is a 3D village you can walk through. <br className="hidden sm:block" />It needs a larger screen and a mouse or trackpad.</p>
        </div>
        <div className="mt-8 flex w-full max-w-[600px] flex-col justify-center gap-3 sm:max-w-none sm:flex-row sm:flex-wrap sm:gap-4">
          <a href={PERSONAL.github} target="_blank" rel="noreferrer" className={link}><Github size={19} aria-hidden />GitHub</a>
          <a href={PERSONAL.linkedin} target="_blank" rel="noreferrer" className={link}><Linkedin size={19} aria-hidden />LinkedIn</a>
          <a href={`mailto:${PERSONAL.email}`} className={link}><Mail size={19} aria-hidden />{PERSONAL.email}</a>
        </div>
      </div>
    </section>
  );
}
