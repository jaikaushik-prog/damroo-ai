import { useState, useRef, useLayoutEffect } from 'react'
import { num, signed } from '../math/format'
import type { Series } from '../math/paths'

export type Trace = { name: string; values: Series; color: string }
type Band = { start: number; end: number; label: string; color: string }
type Props = {
  lines: Trace[]
  domain?: [number, number]
  label: string
  ticks: number[]
  xLabel: (i: number) => string
  yLabel?: (n: number) => string
  format?: (n: number) => string
  histogram?: boolean
  bands?: Band[]
  cursor: number
  onCursor: (i: number) => void
  through?: number
  height?: number
  tip?: boolean
}

function scale(values: Series) {
  const valid = values.filter((v) => v != null)
  if (!valid.length) return [0, 1]
  const low = Math.min(...valid),
    high = Math.max(...valid)
  const pad = (high - low) * 0.1 || 0.5
  return [low - pad, high + pad]
}

// Nulls always start a new segment. Coordinates are in rendered pixels so
// the same x scale and cursor align the price, histogram and market panes.
export function linePath(v: Series, x: (i: number) => number, y: (v: number) => number) {
  return v.map((n, i) => (n == null ? '' : (v[i - 1] == null ? 'M' : 'L') + x(i) + ',' + y(n))).join('')
}
export function Spark({ lines }: { lines: Trace[] }) {
  const [min, max] = scale(lines.flatMap((l) => l.values))
  return (
    <svg viewBox="0 0 130 46" className="spark" aria-hidden>
      <path d="M0 24H130" className="gridline" />
      {lines.map((l) => (
        <path
          key={l.name}
          stroke={l.color}
          fill="none"
          strokeWidth="1.9"
          strokeLinejoin="round"
          d={linePath(
            l.values,
            (i) => 2 + (126 * i) / (l.values.length - 1),
            (v) => 44 - (42 * (v - min)) / (max - min),
          )}
        />
      ))}
    </svg>
  )
}
export function Chart({
  lines,
  label,
  ticks,
  xLabel,
  yLabel = (n) => num(n, 0),
  format = (n) => num(n),
  domain,
  histogram,
  bands = [],
  cursor,
  onCursor,
  through,
  height,
  tip = true,
}: Props) {
  const ref = useRef<HTMLDivElement>(null)
  const [[w, h], resize] = useState([700, 250])
  const [hover, setHover] = useState(false)
  useLayoutEffect(() => {
    const observer = new ResizeObserver(
      ([
        {
          contentRect: { width, height },
        },
      ]) => {
        // A detached chart can receive a final zero-sized observer entry.
        if (width > 100 && height > 80) resize([width, height])
      },
    )
    observer.observe(ref.current!)
    return () => observer.disconnect()
  }, [])
  const last = lines[0].values.length - 1,
    limit = through ?? last
  const visible = lines.map((l) => ({ ...l, values: l.values.slice(0, limit + 1) }))
  const [lo, hi] = domain ?? scale(visible.flatMap((l) => l.values))
  const small = w < 500
  const left = small ? 45 : 56,
    right = w - (small ? 16 : histogram ? 44 : 26),
    top = bands.length ? 30 : 13
  const bottom = h - (histogram ? 90 : 30),
    zero = bottom + 31
  const x = (i: number) => left + ((right - left) * i) / last
  const y = (v: number) => bottom - ((bottom - top) * (v - lo)) / (hi - lo)
  const i = Math.max(0, Math.min(cursor, limit))
  const diff = histogram ? lines[0].values.map((v, j) => v! - lines[1].values[j]!) : []
  const max = Math.max(1, ...diff.map(Math.abs))
  const rows = bottom - top < 110 ? 2 : 4
  const adjacent = bands.length > 1 && bands[0].end === bands[1].start
  const inspect = (client: number) => {
    const index = Math.round(
      ((client - ref.current!.getBoundingClientRect().left - left) / (right - left)) * last,
    )
    onCursor(Math.min(limit, Math.max(0, index)))
    setHover(true)
  }
  return (
    <div
      ref={ref}
      className="chart"
      style={{ height }}
      role="slider"
      aria-label={label}
      tabIndex={0}
      aria-valuemin={0}
      aria-valuemax={limit}
      aria-valuenow={i}
      aria-valuetext={
        xLabel(i) +
        ' ' +
        visible
          .map((l) => l.name + ' ' + (l.values[i] == null ? 'unavailable' : format(l.values[i]!)))
          .join(', ')
      }
      onKeyDown={(e) => {
        if (!['ArrowRight', 'ArrowLeft', 'Home', 'End'].includes(e.key)) return
        e.preventDefault()
        onCursor(
          e.key === 'Home'
            ? 0
            : e.key === 'End'
              ? limit
              : Math.min(limit, Math.max(0, i + (e.key === 'ArrowRight' ? 1 : -1))),
        )
        setHover(true)
      }}
      onBlur={() => setHover(false)}
      onPointerDown={(e) => inspect(e.clientX)}
      onPointerMove={(e) => inspect(e.clientX)}
      onPointerLeave={() => setHover(false)}
    >
      <svg width="100%" height="100%" aria-hidden>
        {Array.from({ length: rows + 1 }, (_, j) => {
          const v = lo + ((hi - lo) * j) / rows
          return (
            <g key={j}>
              <line x1={left} x2={right} y1={y(v)} y2={y(v)} className="gridline" />
              <text x={left - 9} y={y(v) + 4} textAnchor="end">
                {yLabel(v)}
              </text>
            </g>
          )
        })}
        {ticks
          .filter((_, j) => !small || j % 2 === 0 || j === ticks.length - 1)
          .map((j) => (
            <g key={j}>
              <line x1={x(j)} x2={x(j)} y1={top} y2={bottom} className="vertical" />
              <text x={x(j)} y={h - 7} textAnchor={j === last ? 'end' : 'middle'}>
                {xLabel(j)}
              </text>
            </g>
          ))}
        {bands.map((b, index) => (
          <g key={b.label}>
            <rect
              x={x(b.start)}
              width={Math.max(2, x(b.end) - x(b.start))}
              y={top}
              height={bottom - top}
              fill={b.color}
              opacity=".1"
            />
            <line
              x1={x(b.start)}
              x2={x(b.start)}
              y1={top - 3}
              y2={bottom}
              stroke={b.color}
              strokeDasharray="3 4"
            />
            <text
              x={
                adjacent
                  ? x(bands[1].start) + (index === 0 ? -7 : 7)
                  : Math.max(left + 35, Math.min(right - 45, x((b.start + b.end) / 2)))
              }
              y={17}
              className="annotation"
              textAnchor={adjacent ? (index === 0 ? 'end' : 'start') : 'middle'}
              style={{ fill: b.color }}
            >
              {small
                ? b.label.replace('Recovery search', 'Return').replace(' · 30 min', ' 30m')
                : b.label}
            </text>
          </g>
        ))}
        {histogram && (
          <>
            <line x1={left} x2={right} y1={zero} y2={zero} className="gridline" />
            <text x={left - 9} y={zero + 4} textAnchor="end">
              A−B
            </text>
            {diff.map((v, j) => {
              const size = (23 * Math.abs(v)) / max,
                width = ((right - left) / last) * 0.61
              return (
                <rect
                  key={j}
                  x={x(j) - width / 2}
                  y={zero - (v > 0 ? size : 0)}
                  rx="1.2"
                  width={width}
                  height={size}
                  opacity={j === i ? 1 : 0.69}
                  fill={v >= 0 ? 'var(--a)' : 'var(--b)'}
                />
              )
            })}
          </>
        )}
        {visible.map((l) => (
          <path
            key={l.name}
            d={linePath(l.values, x, y)}
            stroke={l.color}
            fill="none"
            strokeLinejoin="round"
            strokeLinecap="round"
            strokeWidth={small ? 1.9 : 2.35}
          />
        ))}
        <line x1={x(i)} x2={x(i)} y1={top - 3} y2={h - 23} stroke="#95a3ae" strokeDasharray="3 4" />
        {histogram && !small && (
          <text x={right + 9} y={y(lines[0].values[last]!) + 4} style={{ fill: 'var(--ink)' }}>
            {num(lines[0].values[last]!, 0)}
          </text>
        )}
        {visible.map(
          (l, j) =>
            l.values[i] != null && (
              <circle
                key={l.name}
                cx={x(i)}
                cy={y(l.values[i]!)}
                r={j === 0 ? 5 : 3}
                stroke={l.color}
                strokeWidth="2"
                fill="var(--panel)"
              />
            ),
        )}
      </svg>
      {tip && hover && (
        <div
          className="tooltip"
          style={{ left: Math.min(w - 151, Math.max(0, x(i) + (i > last / 2 ? -164 : 14))) }}
        >
          <strong>{xLabel(i)}</strong>
          {visible.map((l) => (
            <div className="row" key={l.name} style={{ color: l.color }}>
              {l.name}
              <b>{l.values[i] == null ? '—' : format(l.values[i]!)}</b>
            </div>
          ))}
          {histogram && (
            <div className="row">
              A−B <b>{signed(diff[i])} pt</b>
            </div>
          )}
        </div>
      )}
    </div>
  )
}
