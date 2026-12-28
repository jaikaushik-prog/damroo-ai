import { useLayoutEffect, useMemo, useRef, useState } from 'react'
import { ChevronLeft, ChevronRight, PauseCircle, ScanLine } from 'lucide-react'
import { dateLabel, num, pct, tone } from '../math/format'
import { linePath } from '../ui/Chart'
import { Metric, Segments } from '../ui/base'
import { tracked } from './settings'
import type { Portfolio, Scenario, Book } from './portfolio'
import type { Tracked } from './settings'
import { choiceLabel, colors, dateTitle, names, net, when } from './presentation'

type Props = {
  data: Portfolio
  scenario: Scenario
  focus: Tracked
  choose: (arm: Tracked) => void
  restore: () => void
  risk: () => void
}
const windows = ['Full period', 'To halt', 'Halt detail'] as const
type Window = (typeof windows)[number]

function ExposureStrip({ book: b }: { book: Book }) {
  return (
    <section className="panel performance-strip" aria-label="Book summary">
      <Metric label={b.arm + ' · End NAV'}>{num(b.end_nav)}</Metric>
      <Metric label="Net return" cls={tone(b.net_return)}>
        {net(b.net_return)}
      </Metric>
      <Metric label="Max confirmed DD" cls="loss">
        {pct(b.max_drawdown)}
      </Metric>
      <Metric label="Mean exposure">{pct(b.mean_exposure)}</Metric>
      <Metric label="Fees · NAV">{num(b.fees, 4)}</Metric>
      <Metric label="Slippage · NAV">{num(b.slippage, 4)}</Metric>
      <Metric label="Months ≥ 1%">
        {b.target_months} / {b.measured_months}
      </Metric>
    </section>
  )
}
function Legend({ focus, choose }: Pick<Props, 'focus' | 'choose'>) {
  return (
    <div role="group" aria-label="Focus portfolio" className="book-legend">
      {tracked.map((a) => (
        <button
          key={a}
          aria-label={'Focus ' + names[a]}
          title={choiceLabel(a)}
          aria-pressed={focus === a}
          onClick={() => choose(a)}
        >
          <i style={{ background: colors[a] }} />
          {a}
          <span>
            {a === 'B' ? 'Residual' : a === 'M' ? 'Momentum' : a === 'U' ? 'Ungated' : 'Fortitude'}
          </span>
        </button>
      ))}
    </div>
  )
}

function Timeline({
  scenario,
  focus,
  data,
  from,
  to,
  cursor,
  move,
}: Pick<Props, 'scenario' | 'focus' | 'data'> & {
  from: number
  to: number
  cursor: number
  move: (i: number) => void
}) {
  const ref = useRef<HTMLDivElement>(null)
  const [[w, h], resize] = useState([840, 320])
  const [hover, setHover] = useState(false)
  useLayoutEffect(() => {
    const observer = new ResizeObserver(([{ contentRect: r }]) => {
      if (r.width > 100 && r.height > 160) resize([r.width, r.height])
    })
    observer.observe(ref.current!)
    return () => observer.disconnect()
  }, [])
  const { books } = scenario
  const { calendar } = data
  const { x, navY, ddY, top, mid, lower, bottom, left, right, traces } = useMemo(() => {
    const top = 26,
      mid = Math.round(h * 0.54),
      lower = mid + 32,
      bottom = h - 24,
      left = 42,
      right = w - 16
    const x = (i: number) => left + ((i - from) * (right - left)) / (to - from)
    // Same domains for all eight published series, including when zoomed.
    const navY = (v: number) => mid - ((v - 90) * (mid - top)) / 16
    const ddY = (v: number) => lower - (v * (bottom - lower)) / 0.12
    const traces = tracked.map((a) => {
      const b = books[a]
      const segment = (i: number) => x(i + from)
      return {
        arm: a,
        halt: calendar.indexOf(b.halt!),
        nav: linePath(b.nav!.slice(from, to + 1), segment, navY),
        dd: linePath(b.drawdown!.slice(from, to + 1), segment, ddY),
      }
    })
    return { x, navY, ddY, top, mid, lower, bottom, left, right, traces }
  }, [w, h, from, to, books, calendar])
  const order = [...traces].sort((a, b) => Number(a.arm === focus) - Number(b.arm === focus))
  const selected = books[focus],
    halt = calendar.indexOf(selected.halt!)
  const gaps = selected.nav!.flatMap((v, i) => (v === null && i >= from && i <= to ? [i] : []))
  const ticks = w < 480 ? 2 : 5
  const request = (i: number) => move(Math.max(from, Math.min(i, to)))
  function point(clientX: number) {
    request(
      Math.round(
        from +
          ((clientX - ref.current!.getBoundingClientRect().left - left) * (to - from)) / (right - left),
      ),
    )
    setHover(true)
  }
  const current = (b: Book, i: number) =>
    b.nav![i] === null ? 'Unconfirmed' : num(b.nav![i]!) + ' · ' + pct(b.drawdown![i])
  const grid = (v: number, y: number, drawdown = false) => {
    const line = drawdown ? v === -8 : v === data.start
    return (
      <g key={y}>
        <line
          x1={left}
          x2={right}
          y1={y}
          y2={y}
          stroke={line ? (drawdown ? 'var(--red)' : '#93a2ab') : 'var(--stroke)'}
          strokeDasharray={line ? '5 4' : '2 3'}
        />
        <text
          x={left - 7}
          y={y + 4}
          textAnchor="end"
          style={{ fill: line ? (drawdown ? 'var(--red)' : 'var(--ink)') : undefined }}
        >
          {v}
          {drawdown ? '%' : ''}
        </text>
      </g>
    )
  }
  return (
    <div
      className="chart timeplot"
      ref={ref}
      tabIndex={0}
      role="slider"
      aria-label="Historical NAV and confirmed drawdown"
      aria-valuemin={from}
      aria-valuemax={to}
      aria-valuenow={cursor}
      aria-valuetext={
        when(calendar[cursor]) + ' ' + tracked.map((a) => a + ' ' + current(books[a], cursor)).join(', ')
      }
      onPointerMove={(e) => point(e.clientX)}
      onPointerDown={(e) => point(e.clientX)}
      onPointerLeave={() => setHover(false)}
      onBlur={() => setHover(false)}
      onKeyDown={(e) => {
        const moves: Record<string, number> = {
          Home: from,
          End: to,
          ArrowLeft: cursor - 1,
          ArrowRight: cursor + 1,
          PageUp: cursor + 20,
          PageDown: cursor - 20,
        }
        if (Object.hasOwn(moves, e.key)) {
          e.preventDefault()
          request(moves[e.key])
          setHover(true)
        }
      }}
    >
      <svg width="100%" height="100%" aria-hidden>
        <text x={left} y={14} className="plot-label">
          NAV · {data.start} start
        </text>
        <text x={left} y={lower - 11} className="plot-label">
          Confirmed drawdown
        </text>
        <text x={right} y={lower - 11} textAnchor="end" style={{ fill: 'var(--red)' }}>
          −8% halt
        </text>
        {[90, 95, 100, 105].map((n) => grid(n, navY(n)))}
        {[0, -4, -8, -12].map((n) => grid(n, ddY(n / 100), true))}
        {Array.from({ length: ticks + 1 }, (_, j) => {
          const i = from + Math.round(((to - from) * j) / ticks)
          const label = dateLabel(calendar[i], true)
          return (
            <g key={i}>
              <path
                d={'M' + x(i) + ' ' + top + 'V' + mid + 'M' + x(i) + ' ' + lower + 'V' + bottom}
                stroke="var(--stroke)"
                opacity=".7"
              />
              <text x={x(i)} y={h - 4} textAnchor={j === 0 ? 'start' : j === ticks ? 'end' : 'middle'}>
                {to - from < 120 ? label.slice(0, 6) : label.slice(3)}
              </text>
            </g>
          )
        })}
        {gaps.map((i) => (
          <g key={i} data-gap={calendar[i]}>
            <rect x={x(i) - 2} y={top} width="4" height={mid - top} fill="var(--b)" opacity=".22" />
            <rect
              x={x(i) - 2}
              y={lower}
              width="4"
              height={bottom - lower}
              fill="var(--b)"
              opacity=".22"
            />
            <path d={'M' + (x(i) - 4) + ' ' + (mid + 3) + 'h8l-4 5Z'} fill="var(--b)" />
          </g>
        ))}
        {order.map((t) => (
          <g
            key={t.arm}
            data-path={t.arm}
            fill="none"
            stroke={colors[t.arm]}
            strokeLinejoin="round"
            strokeWidth={t.arm === focus ? 2.15 : 1.35}
            opacity={t.arm === focus ? 1 : 0.7}
          >
            <path d={t.nav} />
            <path d={t.dd} />
          </g>
        ))}
        {order
          .filter((t) => t.halt >= from && t.halt <= to)
          .map((t) => (
            <circle
              key={t.arm}
              data-halt={t.arm}
              cx={x(t.halt)}
              cy={navY(books[t.arm].nav![t.halt]!)}
              r={t.arm === focus ? 4.6 : 3.6}
              strokeWidth="2"
              fill="var(--panel)"
              stroke={colors[t.arm]}
            />
          ))}
        {halt >= from && halt <= to && (
          <>
            <path
              d={'M' + x(halt) + ' 19V' + mid + 'M' + x(halt) + ' ' + lower + 'V' + bottom}
              stroke={colors[focus]}
              strokeDasharray="3 4"
            />
            <text
              className="halt-tag"
              x={w < 525 ? right : Math.max(left + 192, Math.min(x(halt), right - 78))}
              y={14}
              textAnchor={w < 525 ? 'end' : 'middle'}
              style={{ fill: colors[focus] }}
            >
              {focus} halt · {when(selected.halt)}
            </text>
          </>
        )}
        <path
          d={'M' + x(cursor) + ' ' + top + 'V' + mid + 'M' + x(cursor) + ' ' + lower + 'V' + bottom}
          stroke="#e0e8ef"
          strokeDasharray="2 3"
        />
        {order.map(({ arm }) => {
          const b = books[arm]
          return (
            b.nav![cursor] !== null && (
              <g key={arm} stroke={colors[arm]} strokeWidth="2" fill="var(--panel)">
                <circle cx={x(cursor)} cy={navY(b.nav![cursor]!)} r={arm === focus ? 4 : 2.5} />
                <circle cx={x(cursor)} cy={ddY(b.drawdown![cursor]!)} r={arm === focus ? 4 : 2.5} />
              </g>
            )
          )
        })}
      </svg>
      {hover && (
        <div
          className="tooltip"
          style={{ left: Math.max(0, Math.min(w - 182, x(cursor) + (x(cursor) > w / 2 ? -192 : 12))) }}
        >
          <strong>{when(calendar[cursor])}</strong>
          {tracked.map((a) => (
            <div className="row" key={a} style={{ color: colors[a] }}>
              {a}
              <b>{current(books[a], cursor)}</b>
            </div>
          ))}
        </div>
      )}
    </div>
  )
}

const monthNames = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
export function Months({ data, book: b }: { data: Portfolio; book: Book }) {
  const years = [...new Set(data.months.map((s) => s.slice(0, 4)))]
  return (
    <section className="panel pad months">
      <div className="row">
        <h2>{b.arm} · Monthly net returns</h2>
        <small>
          {b.target_months} of {b.measured_months} months reached 1% · {pct(b.target_rate)}
        </small>
      </div>
      <div className="tablewrap" tabIndex={0}>
        <table aria-label={names[b.arm] + ' monthly net returns in percent'}>
          <thead>
            <tr>
              <th>Year</th>
              {monthNames.map((m) => (
                <th key={m}>{m}</th>
              ))}
            </tr>
          </thead>
          <tbody>
            {years.map((y) => (
              <tr key={y}>
                <th scope="row">{y}</th>
                {monthNames.map((m, i) => {
                  const label = y + '-' + String(i + 1).padStart(2, '0')
                  const index = data.months.indexOf(label)
                  const n = b.monthly[index]
                  return (
                    <td
                      key={m}
                      title={index < 0 ? 'Outside window' : label + ' · ' + net(n, 4)}
                      className={n == null ? '' : tone(n)}
                      style={
                        n
                          ? {
                              background:
                                'color-mix(in srgb, currentColor ' +
                                Math.min(25, 5 + Math.abs(n) * 300) +
                                '%, transparent)',
                            }
                          : undefined
                      }
                    >
                      {index < 0 ? '—' : n === null ? 'N/A' : net(n, 3)}
                    </td>
                  )
                })}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <small>
        August 2016 is partial. Cash months remain in the record. A dash marks dates before inception.
        N/A means unobserved.
      </small>
    </section>
  )
}

// For the 46 settings without exported closes, display only the published
// discrete observations. This is a return histogram, never a derived NAV path.
function MonthlyBars({ data, book: b }: { data: Portfolio; book: Book }) {
  const scale = Math.max(0.01, ...b.monthly.map((v) => Math.abs(v ?? 0)))
  const [selected, move] = useState(0)
  const current = b.monthly[selected]
  const last = b.monthly.length - 1
  const change = (i: number) => move(Math.max(0, Math.min(last, i)))
  function label(i: number) {
    return monthNames[Number(data.months[i].slice(-2)) - 1] + ' ' + data.months[i].slice(0, 4)
  }
  return (
    <div className="month-bars">
      <div className="row">
        <h3>{b.arm} · Monthly net return</h3>
        <span className="mono">
          {label(selected)} <b className={tone(current)}>{net(current, 3)}</b>
        </span>
      </div>
      <div
        className="bar-plot"
        role="slider"
        tabIndex={0}
        aria-label="Published monthly returns"
        aria-valuenow={selected}
        aria-valuemin={0}
        aria-valuemax={last}
        aria-valuetext={label(selected) + ' ' + net(current, 3)}
        onKeyDown={(e) => {
          if (!['Home', 'End', 'ArrowLeft', 'ArrowRight'].includes(e.key)) return
          e.preventDefault()
          change(
            e.key === 'Home' ? 0 : e.key === 'End' ? last : selected + (e.key === 'ArrowRight' ? 1 : -1),
          )
        }}
      >
        {b.monthly.map((v, i) => (
          <div
            key={data.months[i]}
            className={i === selected ? 'chosen' : ''}
            onPointerMove={() => move(i)}
            onPointerDown={() => move(i)}
          >
            {v !== null ? (
              <i
                className={tone(v)}
                style={{
                  height: v === 0 ? 1 : (Math.abs(v) / scale) * 48 + '%',
                  top: v < 0 ? '50%' : undefined,
                  bottom: v >= 0 ? '50%' : undefined,
                }}
              />
            ) : (
              <span>×</span>
            )}
          </div>
        ))}
      </div>
      <div className="row">
        <small>{label(0)}</small>
        <small>Zero at centre</small>
        <small>{label(last)}</small>
      </div>
    </div>
  )
}

export function Performance({ data, scenario, focus, choose, restore, risk }: Props) {
  const b = scenario.books[focus]
  const halt = data.calendar.indexOf(b.halt!)
  const [window, zoom] = useState<Window>('Full period')
  const [cursor, move] = useState(halt)
  const from = window === 'Halt detail' ? Math.max(0, halt - 30) : 0
  const to =
    window === 'Full period' ? data.calendar.length - 1 : Math.min(data.calendar.length - 1, halt + 12)
  const at = Math.max(from, Math.min(to, cursor))
  const gaps = b.nav?.flatMap((v, i) => (v === null ? [i] : [])) ?? []
  return (
    <>
      <ExposureStrip book={b} />
      <div className="performance-grid">
        <section className="panel portfolio-plot">
          <div className="row">
            <Legend
              focus={focus}
              choose={(a) => {
                choose(a)
                move(data.calendar.indexOf(scenario.books[a].halt!))
              }}
            />
            {b.nav && (
              <Segments
                label="Chart window"
                value={window}
                items={windows}
                set={(v) => {
                  zoom(v)
                  move(halt)
                }}
              />
            )}
          </div>
          {b.nav ? (
            <>
              <Timeline {...{ data, scenario, focus, from, to, cursor: at, move }} />
              <div className="row plot-controls">
                <div className="inline">
                  <button aria-label="Previous close" disabled={at <= from} onClick={() => move(at - 1)}>
                    <ChevronLeft />
                  </button>
                  <span className="mono">{when(data.calendar[at])}</span>
                  <button aria-label="Next close" disabled={at >= to} onClick={() => move(at + 1)}>
                    <ChevronRight />
                  </button>
                  <span style={{ color: colors[focus] }}>
                    {b.nav[at] === null ? 'Unconfirmed' : num(b.nav[at]!) + ' · ' + pct(b.drawdown![at])}
                  </span>
                </div>
                <button className="link" onClick={() => move(halt)}>
                  <PauseCircle />
                  {focus} halt
                </button>
                {gaps.length > 0 ? (
                  <button
                    className="link amber"
                    onClick={() => {
                      zoom('Full period')
                      move(gaps.find((i) => i > at) ?? gaps[0])
                    }}
                  >
                    <ScanLine />
                    Next gap · {gaps.length}
                  </button>
                ) : (
                  <small>No missing closes</small>
                )}
              </div>
            </>
          ) : (
            <div className="missing-series">
              <MonthlyBars key={focus} data={data} book={b} />
              <h3 className="amber">Daily path unavailable for this setting</h3>
              <p>
                Daily NAV requires ATR at 09:20, 20 bp fees and zero slippage. The bars show this book’s
                published monthly returns.
              </p>
              <button className="secondary" onClick={restore}>
                Show published {b.minimum}/60 paths
              </button>
            </div>
          )}
        </section>
        <aside className="panel pad halt-story">
          <div className="row">
            <h2>{names[focus]}</h2>
            <span className="mono">{b.minimum}/60</span>
          </div>
          <h3 className="loss">{dateTitle(b)}</h3>
          <p>
            The 8% close threshold queued liquidation. Cash stayed in the book through December 2021 with
            no restart.
          </p>
          <div className="return-list">
            <div>
              <small>Net over full period</small>
              <small>Return</small>
              <small>Halt</small>
            </div>
            {tracked.map((a) => (
              <button
                key={a}
                aria-pressed={a === focus}
                onClick={() => {
                  choose(a)
                  move(data.calendar.indexOf(scenario.books[a].halt!))
                }}
              >
                <span style={{ color: colors[a] }}>
                  {a} ·{' '}
                  {a === 'B' ? 'Residual' : a === 'M' ? 'Momentum' : a === 'U' ? 'Ungated' : 'Fortitude'}
                </span>
                <span className={tone(scenario.books[a].net_return)}>
                  {net(scenario.books[a].net_return)}
                </span>
                <span>{when(scenario.books[a].halt)}</span>
              </button>
            ))}
          </div>
          <button className="secondary" onClick={risk}>
            Inspect {focus} risk and exits
          </button>
        </aside>
      </div>
      <Months data={data} book={b} />
    </>
  )
}
