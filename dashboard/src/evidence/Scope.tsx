import { BookOpenCheck, Layers, LockKeyhole } from 'lucide-react'
import { study } from './development'
import { portfolioResults, reserved } from './portfolio'

export function EvidenceScope() {
  return (
    <div className="source-strip" aria-label="Evidence sources">
      <span>
        <BookOpenCheck />
        {study.source}
      </span>
      <span>
        <Layers />
        {portfolioResults.source} <b>{portfolioResults.status}</b>
      </span>
      <span>
        <LockKeyhole />
        {reserved.source} <b>{reserved.status}</b>
      </span>
    </div>
  )
}
