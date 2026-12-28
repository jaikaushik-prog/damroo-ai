import { BookOpenCheck, Layers, LockKeyhole, CalendarDays, FlaskConical, ArrowLeft } from 'lucide-react'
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

type Period = 'Development' | 'Validation' | 'Synthetic preview'
type Change = (period: Period) => void
export function PeriodSelector({ period, change }: { period: Period; change: Change }) {
  return (
    <label className={'period-select' + (period === 'Synthetic preview' ? ' invented' : '')}>
      <CalendarDays aria-hidden="true" />
      <select
        aria-label="Research period"
        value={period}
        onChange={(e) => {
          const value = e.currentTarget.value
          if (value === 'Development' || value === 'Validation') change(value)
        }}
      >
        <option value="Development">Development 2016–2021</option>
        <option value="Validation">Historical validation 2022–2023</option>
        <option disabled>Reserved evaluation 2024–2025 — sealed</option>
        {period === 'Synthetic preview' && <option disabled>Synthetic preview</option>}
      </select>
    </label>
  )
}

export function ValidationScope({ preview, change }: { preview: boolean; change: Change }) {
  return (
    <div className="source-strip validation-scope">
      {preview ? (
        <>
          <span className="amber">
            <FlaskConical /> Synthetic preview · Invented data only
          </span>
          <button onClick={() => change('Validation')}>
            <ArrowLeft /> Back to validation
          </button>
        </>
      ) : (
        <span>
          <Layers /> C5B · Historical simulation · Descriptive
        </span>
      )}
      <span>
        <LockKeyhole />
        {reserved.source} <b>{reserved.status}</b>
      </span>
    </div>
  )
}
