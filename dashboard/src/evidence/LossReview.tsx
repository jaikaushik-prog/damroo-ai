import { useState } from 'react'
import { ArrowRight, Equal, Plus } from 'lucide-react'
import { num, pct, signed, tone } from '../math/format'
import { Segments } from '../ui/base'
import { strictLoss as loss, withoutHalt, lastSale } from './forensics'
import type { Portfolio } from './portfolio'
import { names, colors, when, pp } from './presentation'
import { minima, primary, tracked, type Setting, type Tracked } from './settings'

export function SaleTiming() {
  return (
    <>
      F was <strong>{num(lastSale.leadPp)} points ahead</strong> when B finished selling on{' '}
      {when(lastSale.date)}. The final gap arose while B was in cash.
    </>
  )
}

function Breakdown({ data }: { data: Portfolio }) {
  const f = data.scenario(primary).books.F
  const admitted = data.audit.coverage[60].gates.ADMIT
  const feeShare = loss.feeNav / loss.netNav
  return (
    <section className="panel loss-account" aria-label="Strict Fortitude loss breakdown">
      <div className="loss-equation">
        <div className="row">
          <h2>Where the money went</h2>
          <small>F · 60/60 · NAV from {data.start}</small>
        </div>
        <div className="loss-arithmetic">
          <div>
            <small>Gross price P&amp;L</small>
            <b className="loss">{signed(loss.grossNav, 4)}</b>
          </div>
          <Plus aria-hidden />
          <div>
            <small>Fees</small>
            <b className="amber">{signed(loss.feeNav, 4)}</b>
          </div>
          <Equal aria-hidden />
          <div>
            <small>Terminal net</small>
            <b>{signed(loss.netNav, 4)}</b>
          </div>
        </div>
        <div className="loss-band" aria-hidden>
          <i style={{ width: feeShare * 100 + '%' }} />
        </div>
        <p>
          Fees made up {pct(feeShare, 1)} of the net loss. Monthly losses and stop overruns are already
          included.
        </p>
      </div>
      <div>
        <h3>September 2018</h3>
        <div className="impact loss">
          {num(loss.monthNav)} <small>NAV</small>
        </div>
        <div className="month-pool" aria-hidden>
          <i style={{ width: loss.sharePct + '%' }} />
        </div>
        <p>
          September accounted for <strong>{num(loss.sharePct)}%</strong> of total losses across the{' '}
          {loss.losingMonths} losing months.
        </p>
      </div>
      <div>
        <h3>After the permanent halt</h3>
        <div className="impact">
          {f.halt_skip} <small>of {admitted} admitted cohorts</small>
        </div>
        <div className="cohort-strip" aria-hidden>
          {Array.from({ length: admitted }, (_, i) => (
            <i key={i} className={i < admitted - f.halt_skip ? 'ordered' : ''} />
          ))}
        </div>
        <p>
          F ordered on <strong>{f.ordered_cohorts}</strong> dates. The halt blocked the next{' '}
          {f.halt_skip} admissions.
        </p>
      </div>
    </section>
  )
}

// Two observed endpoints on a fixed scale. The connector denotes a
// difference between books, never an intervening time series.
function Pair({
  original,
  diagnostic,
  drawdown = false,
}: {
  original: number
  diagnostic: number
  drawdown?: boolean
}) {
  const [lo, hi] = drawdown ? [-24, 0] : [-10, 25]
  const place = (p: number) => (100 * (p - lo)) / (hi - lo)
  const a = place(original),
    b = place(diagnostic)
  const label = drawdown ? 'maximum confirmed drawdown' : 'net return'
  return (
    <span className="pair-values">
      <span>
        <span className="sr-label">Permanent halt {label} </span>
        {signed(original, 2)}%
      </span>
      <span className="pair-rail" aria-hidden>
        <i className="pair-zero" style={{ left: place(0) + '%' }} />
        <i className="pair-span" style={{ left: Math.min(a, b) + '%', width: Math.abs(b - a) + '%' }} />
        <i className="with-halt" style={{ left: a + '%' }} />
        <i className="no-halt" style={{ left: b + '%' }} />
      </span>
      <span className={drawdown ? '' : tone(diagnostic)}>
        <span className="sr-label">No halt {label} </span>
        {signed(diagnostic, 2)}%
      </span>
    </span>
  )
}

function Comparison({ data }: { data: Portfolio }) {
  const [minimum, set] = useState<Setting['minimum']>(60)
  const [focus, choose] = useState<Tracked>('F')
  const { books } = data.scenario({ ...primary, minimum })
  const paired = withoutHalt[minimum]
  const selected = books[focus],
    alternative = paired[focus]
  return (
    <section className="panel halt-comparison" aria-label="Permanent halt versus no halt">
      <div className="row">
        <h2>What changed without the halt?</h2>
        <div className="inline">
          <div className="pair-key">
            <i className="with-halt" />
            Permanent halt <i className="no-halt" />
            No halt
          </div>
          <Segments
            label="Halt comparison coverage"
            items={minima}
            value={minimum}
            set={set}
            render={(n) => n + '/60'}
          />
        </div>
      </div>
      <p>
        R4A · Exploratory historical comparison. Only the permanent 8% halt changed. Both books matched
        through the trigger. Stops, limits, fees and gates stayed in force.
      </p>
      <div className="halt-grid halt-labels" aria-hidden>
        <span>Portfolio</span>
        <span>Net return</span>
        <span>Max confirmed drawdown</span>
        <span>Return change</span>
      </div>
      {tracked.map((arm) => {
        const p = books[arm],
          d = paired[arm]
        return (
          <button
            className="halt-grid"
            key={arm}
            data-halt-arm={arm}
            aria-pressed={focus === arm}
            onClick={() => choose(arm)}
          >
            <span className="pair-name">
              <b style={{ color: colors[arm] }}>{arm}</b>
              {names[arm]}
            </span>
            <Pair original={p.net_return * 100} diagnostic={d.returnPct} />
            <Pair original={p.max_drawdown * 100} diagnostic={d.drawdownPct} drawdown />
            <span className="pair-delta">
              <span className="sr-label">Return change </span>
              {pp(d.changePp)}
            </span>
          </button>
        )
      })}
      <div className="pair-note" role="status">
        <p>
          <strong>
            {focus} halted on {when(selected.halt)}.
          </strong>{' '}
          Without the halt, mean exposure rose from {pct(selected.mean_exposure)} to{' '}
          {num(alternative.exposurePct)}%. Its worst drawdown{' '}
          {Math.abs(selected.max_drawdown) * 100 < Math.abs(alternative.drawdownPct)
            ? 'deepened'
            : 'eased'}
          .
        </p>
        <small>Changes use unrounded results. No daily paths for the no-halt books.</small>
      </div>
    </section>
  )
}

export function LossReview({ data, verdict }: { data: Portfolio; verdict: () => void }) {
  const f = data.scenario(primary).books.F
  return (
    <>
      <Breakdown data={data} />
      <div className="trigger-line row">
        <p>
          <strong>
            {when(f.halt)} · {num(loss.atTrigger)} NAV at the halt.
          </strong>{' '}
          Liquidation changed NAV by {signed(loss.afterTrigger, 2)} to {num(f.end_nav)}. The halt kept F
          in cash after the loss.
        </p>
        <button className="link" onClick={verdict}>
          Read the verdict <ArrowRight />
        </button>
      </div>
      <Comparison data={data} />
      <div className="sim-notes">
        <p>
          <strong>Strict F versus B.</strong> <SaleTiming />
        </p>
        <p>
          <strong>Participation carried risk.</strong> Without the halt, F still trailed B and M at both
          coverage levels. R4A did not test a bounded restart.
        </p>
      </div>
    </>
  )
}
