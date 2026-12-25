import { ChevronDown } from "lucide-react";

/** Two short arrows running down: more is waiting below. Stands in for the hidden scrollbar. */
export default function ScrollCue({ show, className, label, onClick }: { show: boolean; className: string; label: string; onClick: () => void }) {
  return (
    <button type="button" onClick={onClick} aria-label={label} title={label} tabIndex={show ? 0 : -1} aria-hidden={!show} data-show={show} className={`village-cue ${className}`}>
      <ChevronDown aria-hidden /><ChevronDown aria-hidden />
    </button>
  );
}
