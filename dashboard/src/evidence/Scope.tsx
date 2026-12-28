import { BookOpenCheck, Layers, LockKeyhole } from 'lucide-react'
import { reserved } from './settings'
export function EvidenceScope({
  simulation,
  change,
}: {
  simulation: boolean
  change: (net: boolean) => void
}) {
  return (
    <div className="source-strip" role="group" aria-label="Evidence sources">
      <button aria-pressed={!simulation} onClick={() => change(false)}>
        <BookOpenCheck /> Historical gross selection diagnostics
      </button>
      <button aria-pressed={simulation} onClick={() => change(true)}>
        <Layers /> Exploratory historical portfolio simulation
      </button>
      <span>
        <LockKeyhole />
        {reserved.source} <b>{reserved.status}</b>
      </span>
    </div>
  )
}
