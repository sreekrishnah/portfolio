"use client";
interface Props {
  labels: string[];
  current: number;
  onSelect: (i: number) => void;
}

/** Journey progress down the left edge: one dot per stop. */
export default function NavDots({ labels, current, onSelect }: Props) {
  return (
    <nav aria-label="Village stops" className="village-dots fixed z-30 flex flex-col">
      {labels.map((label, i) => (
        <button key={label} type="button" onClick={() => onSelect(i)} aria-label={label} aria-current={i === current ? "step" : undefined} className="group relative flex flex-1 items-center rounded-full">
          <span className="flex w-6 justify-center">
            <span
              className="rounded-full transition-all duration-300"
              style={i === current ? { width: 15, height: 15, background: "var(--color-coral)", boxShadow: "0 0 14px var(--color-coral)" } : { width: 12, height: 12, background: "#8d9ab3" }}
            />
          </span>
          <span className="pointer-events-none absolute left-full ml-1 whitespace-nowrap rounded-md border border-peach/50 bg-navy-deep px-2 py-0.5 text-xs text-white opacity-0 transition-opacity group-hover:opacity-100 group-focus-visible:opacity-100">{label}</span>
        </button>
      ))}
    </nav>
  );
}
