import {
  Award, Blocks, BrainCircuit, BriefcaseBusiness, ClipboardCheck, Cloud, CloudSun, CodeXml, Database, FileText, GitBranch, GitPullRequest, Github, Goal, GraduationCap,
  Handshake, Landmark, Laptop, Layers, Linkedin, Mail, MessageCircle, Milestone, PenTool, Puzzle, Rocket, Send, Server, Terminal, User, type LucideProps,
} from "lucide-react";

const LEAVES = Array.from({ length: 5 }, (_, i) => { const a = 0.45 + i * 0.5; return { x: 9 * Math.sin(a), y: 9 * Math.cos(a), turn: -35 - (a * 180) / Math.PI }; });
/** Laurel wreath of the Achievements sign. */
function Laurel({ size, className }: LucideProps) {
  return (
    <svg width={size} height={size} viewBox="-12 -12 24 24" fill="currentColor" className={className} aria-hidden>
      {[1, -1].map((s) => (
        <g key={s} transform={`scale(${s} 1)`}>
          <path d="M1 9.6A9 9 0 0 0 7.6 -5" fill="none" stroke="currentColor" strokeWidth="1.1" />
          {LEAVES.map((l) => <ellipse key={l.turn} cx={l.x} cy={l.y} rx="3.1" ry="1.45" transform={`rotate(${l.turn} ${l.x} ${l.y})`} />)}
        </g>
      ))}
    </svg>
  );
}

const ICONS = {
  agile: ClipboardCheck, ai: BrainCircuit, award: Award, bank: Landmark, blocks: Blocks, briefcase: BriefcaseBusiness, chat: MessageCircle, cloud: Cloud, code: CodeXml,
  database: Database, design: PenTool, file: FileText, git: GitBranch, github: Github, goal: Goal, handshake: Handshake, laptop: Laptop, laurel: Laurel, layers: Layers,
  learn: GraduationCap, linkedin: Linkedin, mail: Mail, milestone: Milestone, pull: GitPullRequest, puzzle: Puzzle, rocket: Rocket, send: Send, server: Server,
  terminal: Terminal, user: User, weather: CloudSun,
};
export type IconName = keyof typeof ICONS;
/** Drawn as filled shapes, as in the design. */
const SOLID = new Set<IconName>(["cloud", "github", "layers", "linkedin", "puzzle", "rocket", "send", "user"]);

export default function Icon({ name, size = "1em", className = "" }: { name: IconName; size?: string | number; className?: string }) {
  const Shape = ICONS[name], solid = SOLID.has(name);
  return <Shape size={size} fill={solid ? "currentColor" : "none"} strokeWidth={solid ? 1.2 : 2.2} className={`shrink-0 ${className}`} aria-hidden />;
}
