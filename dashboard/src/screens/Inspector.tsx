import { useEffect, useState } from 'react'
import { ArrowLeft, ChevronLeft, ChevronRight, Pause, Play, RotateCcw } from 'lucide-react'
import {
  burst,
  examples,
  syntheticDay,
  recovery,
  shock,
  residual,
  move as changeIn,
  type Example,
  type Variant,
} from '../math/paths'
import { clock, signed } from '../math/format'
import { Chart } from '../ui/Chart'
import { colors, Head, Legend, Row, Segments } from '../ui/base'

const titles = ['F2 · Burst', 'F3 · Shock', 'F4 · Recovery']
const terms = [
  [
    'Strongest 30 minutes',
    'Check every complete six-bar run inside a day. Keep the largest positive market-adjusted move. A larger burst relative to risk lowers the score.',
    'F2 = −max(0, best burst) / risk',
    'Use at least 54 usable days in 60 regular sessions. Risk is the square root of average daily squared residuals summed within each day. Exclude overnight jumps.',
  ],
  [
    'Did the defence last?',
    'Use the first 15-minute market shock. Add only negative residual movement over the next 30 minutes. A rebound cannot boost the initial response.',
    'Event = (initial + min(0, follow-up)) / prior risk',
    'F3 uses the median of at least 12 events in 126 regular dates. Missing earlier slots can obscure the first shock. Never substitute a later one.',
  ],
  [
    'Did strength survive recovery?',
    'Freeze the latest market high on the first 40 log bp drop. End at the first later close within 5 log bp of the high or better. Keep any overshoot.',
    'Trip = stock move − β × market move',
    'F4 uses the median of at least eight completed trips in 126 regular dates. An open trip expires at the close.',
  ],
]
const bp = (v: number | null) => (v == null ? 'Unavailable' : signed(v, 1) + ' bp')
const time = (i: number) => (i < 0 ? '—' : clock(i))
const ticks = [0, 12, 24, 36, 48, 60, 75]

export function Inspector({
  initial,
  checkpoint,
  back,
  onExample,
}: {
  checkpoint?: 'shock' | 'follow'
  initial: Example
  back: () => void
  onExample: (v: Example) => void
}) {
  const [kind, change] = useState(initial)
  const [variant, scenario] = useState<Variant>('Complete')
  const boundary = checkpoint
    ? shock(syntheticDay('Complete', 'Shock').M, 75).start + (checkpoint === 'shock' ? 3 : 9)
    : null
  const [through, cut] = useState(boundary ?? 75)
  const [cursor, move] = useState(boundary ?? (initial === 'Burst' ? 18 : initial === 'Shock' ? 30 : 56))
  const [playing, play] = useState(false)
  const idx = examples.indexOf(kind)
  const [title, detail, formula, minima] = terms[idx]
  const { A, B, M } = syntheticDay(variant, kind)
  const j = burst(A, M, through),
    k = burst(B, M, through)
  const s = shock(M, through),
    r = recovery(M, through)
  const complete = s.status === 'Complete'
  const status =
    idx === 0
      ? j.valid === 0
        ? 'Awaiting window'
        : variant === 'Missing bar' && through >= 15
          ? 'Partial grid'
          : through === 75
            ? 'Complete'
            : 'In progress'
      : idx === 1
        ? s.status
        : r.status
  const bands = []
  if (idx === 0) {
    if (j.start >= 0)
      bands.push({ start: j.start, end: j.start + 6, label: 'A · 30 min', color: colors.a })
    if (k.start >= 0 && k.start >= j.start + 6)
      bands.push({ start: k.start, end: k.start + 6, label: 'B · 30 min', color: colors.b })
  }
  if (idx === 1 && s.start >= 0) {
    bands.push({ start: s.start, end: s.start + 3, label: 'Shock', color: 'var(--red)' })
    if (through > s.start + 3)
      bands.push({
        start: s.start + 3,
        end: Math.min(through, s.start + 9),
        label: '+30m',
        color: colors.f,
      })
  }
  if (idx === 2 && r.trigger >= 0) {
    bands.push({ start: r.anchor, end: r.trigger, label: 'Drop', color: 'var(--red)' })
    if (through > r.trigger)
      bands.push({
        start: r.trigger,
        end: r.end >= 0 ? r.end : through,
        label: 'Recovery search',
        color: colors.f,
      })
  }
  const shared = {
    ticks,
    xLabel: clock,
    yLabel: (v: number) => signed(v, 0),
    format: (v: number) => bp(v),
    cursor,
    onCursor: move,
    through,
  }
  function advance(n: number) {
    play(false)
    cut(n)
    move(n)
  }
  useEffect(() => {
    if (!playing) return
    if (through === 75) {
      play(false)
      return
    }
    const timer = setTimeout(() => {
      cut(through + 1)
      move(through + 1)
    }, 190)
    return () => clearTimeout(timer)
  }, [playing, through])
  const shockRows = [A, B].map((line) => {
    const first = s.start < 0 ? null : residual(line, M, s.start, s.start + 3)
    const later = complete ? residual(line, M, s.start + 3, s.start + 9) : null
    return [first, later, first == null || later == null ? null : first + Math.min(0, later)]
  })
  const readout = status === 'Complete' ? investmentReading() : null
  function investmentReading() {
    if (idx === 0 && j.best !== null && k.best !== null)
      return (
        <>
          A’s best half-hour gained <b>{bp(j.best)}</b> against the market versus B’s <b>{bp(k.best)}</b>
          . A depends more on one burst. The 60-session risk scale is unknown.
        </>
      )
    if (idx === 1) {
      const [[a, , retainedA], [b, , retainedB]] = shockRows
      if (a == null || b == null || retainedA == null || retainedB == null) return null
      return (
        <>
          A led by <b>{(a - b).toFixed(1)} bp</b> at {clock(s.start + 3)}. After 30 minutes B led by{' '}
          <b>{(retainedB - retainedA).toFixed(1)} bp</b>. A gave back more of its defence. Persistence
          across shocks is unknown.
        </>
      )
    }
    if (idx === 2 && r.end >= 0)
      return (
        <>
          The market recovered by {clock(r.end)}. A finished at{' '}
          <b>{bp(residual(A, M, r.anchor, r.end))}</b> while B retained{' '}
          <b>{bp(residual(B, M, r.anchor, r.end))}</b> of excess strength. One trip cannot establish a
          pattern.
        </>
      )
    return null
  }
  return (
    <>
      <Head
        title={
          [
            'Does one burst explain the gain?',
            'Did the stock hold up after the shock?',
            'Who kept the gain after recovery?',
          ][idx]
        }
        sub={
          <>
            <strong>
              {readout
                ? idx === 0
                  ? 'A relies more on one burst.'
                  : idx === 1
                    ? 'B kept more of its initial defence.'
                    : 'B held more relative strength.'
                : idx === 1 && status === 'Follow-up pending'
                  ? 'A leads at the shock. The follow-up is pending.'
                  : status + '.'}
            </strong>{' '}
            Independent illustration only. These paths generated no scores or tickets.
          </>
        }
      >
        <button className="secondary" onClick={back}>
          <ArrowLeft /> Decision ticket
        </button>
      </Head>
      <div className="row options">
        <Segments
          items={examples}
          value={kind}
          set={(v) => {
            change(v)
            onExample(v)
            scenario('Complete')
            advance(75)
            move([18, 30, 56][examples.indexOf(v)])
          }}
          label="Event"
          render={(v) => titles[examples.indexOf(v)]}
        />
        <Segments
          items={
            kind === 'Recovery'
              ? (['Complete', 'Incomplete', 'Missing bar'] as const)
              : (['Complete', 'Missing bar'] as const)
          }
          value={variant}
          set={(v) => {
            scenario(v)
            advance(75)
          }}
          label="Path scenario"
        />
      </div>
      <div className="layout">
        <section className="panel intraday">
          <div className="row charthead">
            <h2>Stocks · log bp from open</h2>
            <Legend
              items={[
                ['A  ' + bp(A[cursor]), colors.a],
                ['B  ' + bp(B[cursor]), colors.b],
              ]}
            />
          </div>
          <Chart
            {...shared}
            label="Five-minute stocks"
            domain={[-100, 180]}
            bands={bands}
            height={208}
            lines={[
              { name: 'Stock A', values: A, color: colors.a },
              { name: 'Stock B', values: B, color: colors.b },
            ]}
          />
          <div className="row charthead">
            <h2>Market · log bp from open</h2>
            <b className="mono">
              {clock(cursor)} · {bp(M[cursor])}
            </b>
          </div>
          <Chart
            {...shared}
            label="Five-minute market"
            domain={[-100, 40]}
            bands={bands}
            height={178}
            lines={[{ name: 'Market', values: M, color: colors.m }]}
          />
          <div className="timeline">
            <button className="icon secondary" aria-label="Rewind" onClick={() => advance(0)}>
              <RotateCcw />
            </button>
            <button
              className="icon primary"
              aria-label={playing ? 'Pause' : 'Play session'}
              onClick={() => {
                if (through === 75) advance(0)
                play(!playing)
              }}
            >
              {playing ? <Pause /> : <Play />}
            </button>
            <button
              className="icon"
              aria-label="Previous bar"
              disabled={!through}
              onClick={() => advance(through - 1)}
            >
              <ChevronLeft />
            </button>
            <input
              type="range"
              min={0}
              max={75}
              value={through}
              aria-label="Session through"
              aria-valuetext={clock(through)}
              onChange={(e) => advance(e.target.valueAsNumber)}
            />
            <button
              className="icon"
              aria-label="Next bar"
              disabled={through === 75}
              onClick={() => advance(through + 1)}
            >
              <ChevronRight />
            </button>
            <b className="mono">{clock(through)} IST</b>
          </div>
          <div className="row pad compact">
            <small>{through} / 75 bars · 5 minutes each</small>
            <button className="link" onClick={() => advance([18, 36, 56][idx])}>
              Jump to example
            </button>
            <button className="link" onClick={() => advance(75)}>
              Session close
            </button>
          </div>
          {idx === 1 && s.start >= 0 && (
            <div className="checkpoints">
              {[0, 2].map((step) => {
                const at = s.start + (step === 0 ? 3 : 9)
                const a = shockRows[0][step],
                  b = shockRows[1][step]
                const lead = a == null || b == null ? null : b - a
                return (
                  <button
                    key={step}
                    disabled={at > through || lead == null}
                    onClick={() => {
                      play(false)
                      move(at)
                    }}
                    aria-pressed={cursor === at}
                  >
                    <small>
                      {clock(at)} · {step === 0 ? 'After shock' : 'After follow-up'}
                    </small>
                    <b className={lead == null || lead === 0 ? '' : lead > 0 ? 'amber' : 'blue'}>
                      {lead == null
                        ? through < at
                          ? 'Pending'
                          : 'Unavailable'
                        : lead === 0
                          ? 'Even'
                          : 'Stock ' +
                            (lead > 0 ? 'B' : 'A') +
                            ' leads by ' +
                            Math.abs(lead).toFixed(1) +
                            ' bp'}
                    </b>
                  </button>
                )
              })}
            </div>
          )}
        </section>
        <aside className="panel pad stack">
          <div className="row">
            <span className="eyebrow">
              F{idx + 2} · {kind}
            </span>
            <span className={'status ' + (status === 'Complete' ? 'gain' : 'amber')} role="status">
              {status}
            </span>
          </div>
          <h2>{title}</h2>
          {readout && (
            <div className="reading">
              <p>{readout}</p>
            </div>
          )}
          {!readout && <p>{detail}</p>}
          {idx === 0 ? (
            <div>
              <Row label="Valid runs">{j.valid} / 70</Row>
              {[j, k].map(({ start, best }, i) => (
                <Row
                  key={i}
                  label={
                    (i ? 'B' : 'A') +
                    ' · ' +
                    (start >= 0 ? clock(start) + '–' + clock(start + 6) : 'No burst')
                  }
                  cls={i ? 'amber' : 'blue'}
                >
                  {bp(best)}
                </Row>
              ))}
            </div>
          ) : idx === 1 ? (
            <div>
              <Row label="Shock window">
                {s.start < 0 ? '—' : clock(s.start) + '–' + clock(s.start + 3)}
              </Row>
              <Row label="Market · trigger ≤ −35 bp">
                {bp(s.start < 0 ? null : changeIn(M, s.start, s.start + 3))}
              </Row>
              <div className="tablewrap">
                <table>
                  <thead>
                    <tr>
                      <th>Residual</th>
                      <th className="blue">A</th>
                      <th className="amber">B</th>
                    </tr>
                  </thead>
                  <tbody>
                    {['First 15m', 'Next 30m', 'Retained'].map((name, i) => (
                      <tr key={name}>
                        <td>{name}</td>
                        {shockRows.map((v, j) => (
                          <td key={j}>{bp(v[i])}</td>
                        ))}
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
              <small>Illustrative same-slot fifth percentile of −35 bp, below the −20 bp floor.</small>
            </div>
          ) : (
            <div>
              <Row label="Anchor · trigger · end">
                {[r.anchor, r.trigger, r.end].map(time).join(' / ')}
              </Row>
              {[A, B].map((line, i) => (
                <Row key={i} label={'Stock ' + (i ? 'B' : 'A') + ' · trip'} cls={i ? 'amber' : 'blue'}>
                  {bp(r.end < 0 ? null : residual(line, M, r.anchor, r.end))}
                </Row>
              ))}
            </div>
          )}

          {variant === 'Missing bar' && through >= [15, 34, 41][idx] && (
            <p className="amber">
              {
                [
                  'Runs spanning the missing boundary are excluded.',
                  'The follow-up has a gap. This event cannot count.',
                  'The gap hides possible recovery. The trip is unobservable.',
                ][idx]
              }
            </p>
          )}
          {status === 'Incomplete' && (
            <p className="amber">
              All bars were observed. The market never recovered by 15:30, so this trip does not count.
            </p>
          )}
          <details className="method-details">
            <summary>Event rules and formula · F{idx + 2}</summary>
            {readout && <p>{detail}</p>}
            <div className="callout stack tight">
              <b>{formula}</b>
              <p>{minima}</p>
            </div>
            <small>
              β = 1 · Subtract the market move in log bp. A single day cannot establish a factor score.
            </small>
          </details>
        </aside>
      </div>
    </>
  )
}
