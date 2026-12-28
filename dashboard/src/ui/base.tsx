import { useEffect, useRef } from 'react'
import type { ReactNode } from 'react'
import { X } from 'lucide-react'
import type { Fee } from '../engine/contract'
export const colors = { a: 'var(--a)', b: 'var(--b)', m: 'var(--market)', f: 'var(--lime)' }
export function Segments<T extends string | number>({
  items,
  value,
  set,
  label,
  render,
}: {
  items: readonly T[]
  value: T
  set: (v: T) => void
  label: string
  render?: (v: T) => ReactNode
}) {
  return (
    <div className="segments" role="group" aria-label={label}>
      {items.map((v) => (
        <button key={v} aria-pressed={v === value} onClick={() => set(v)}>
          {render ? render(v) : v}
        </button>
      ))}
    </div>
  )
}
export function Fees({
  fee,
  set,
  scope,
}: {
  fee: Fee
  set: (v: Fee) => void
  scope: 'Case' | 'Sandbox' | 'Lab'
}) {
  return (
    <div className="inline">
      <span className="fee-scope" title={scope + ' fees per executed side'}>
        {scope} fee<span> / side</span>
      </span>
      <Segments
        label={scope + ' fee per side'}
        items={[20, 40] as const}
        value={fee}
        set={set}
        render={(v) => v + ' bp'}
      />
    </div>
  )
}
export function Metric({
  label,
  children,
  cls = '',
}: {
  label: string
  children: ReactNode
  cls?: string
}) {
  return (
    <div className={'metric ' + cls}>
      <small>{label}</small>
      <strong>{children}</strong>
    </div>
  )
}
export function Row({
  label,
  children,
  cls = '',
}: {
  label: string
  children: ReactNode
  cls?: string
}) {
  return (
    <div className="row detail">
      <span>{label}</span>
      <b className={cls}>{children}</b>
    </div>
  )
}
export function Legend({ items }: { items: [string, string][] }) {
  return (
    <div className="legend">
      {items.map(([label, color]) => (
        <span key={label}>
          <i style={{ background: color }} />
          {label}
        </span>
      ))}
    </div>
  )
}
export function Modal({
  title,
  children,
  close,
}: {
  title: string
  children: ReactNode
  close: () => void
}) {
  const ref = useRef<HTMLDialogElement>(null)
  useEffect(() => {
    ref.current?.showModal()
  }, [])
  return (
    <dialog
      ref={ref}
      onCancel={close}
      aria-label={title}
      onClick={(e) => {
        if (e.target === ref.current) close()
      }}
    >
      <article className="stack">
        <div className="row">
          <h2>{title}</h2>
          <button aria-label="Close" className="icon" onClick={close}>
            <X />
          </button>
        </div>
        {children}
      </article>
    </dialog>
  )
}
export function Head({ title, sub, children }: { title: string; sub: ReactNode; children?: ReactNode }) {
  return (
    <div className="hero row">
      <div>
        <h1>{title}</h1>
        <p>{sub}</p>
      </div>
      {children}
    </div>
  )
}
export function Slider({
  label,
  value,
  min,
  max,
  step = 1,
  set,
  display,
}: {
  label: string
  value: number
  min: number
  max: number
  step?: number
  set: (v: number) => void
  display: string
}) {
  return (
    <label className="slider">
      <span className="row">
        {label}
        <b>{display}</b>
      </span>
      <input
        type="range"
        aria-label={label}
        aria-valuetext={display}
        min={min}
        max={max}
        step={step}
        value={value}
        onChange={(e) => set(e.target.valueAsNumber)}
      />
    </label>
  )
}
