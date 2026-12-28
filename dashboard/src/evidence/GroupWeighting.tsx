import { useState } from 'react'
import { ChevronDown } from 'lucide-react'
import { dateLabel, num, signed, tone } from '../math/format'
import { minima } from './settings'
import { pp, when } from './presentation'
import {
  votes,
  comparisons,
  coverage as gap,
  afterHaltPp,
  afterHaltShare,
  type Method,
} from './weighting'
import './weighting.css'

const methods: Method[] = ['W0', 'WG']
const voteCount = (method: Method) => votes[method].reduce<number>((sum, n) => sum + n, 0)
const policy = { 60: 'Strict', 58: 'Sensitivity' }
const interval = ([lo, hi]: readonly [number, number], digits = 2) =>
  signed(lo, digits) + ' to ' + signed(hi, digits) + ' bp'

function Votes() {
  return (
    <section className="weight-votes">
      <h2>How much does each factor count?</h2>
      {methods.map((method) => (
        <div className="vote-split" key={method}>
          <strong>
            {method} · {method === 'W0' ? 'Equal weighting' : 'Group-balanced weighting'}
          </strong>
          <div>
            {votes[method].map((weight, i) => (
              <span key={i} style={{ flex: weight }}>
                F{i + 1} 1/{voteCount(method) / weight}
              </span>
            ))}
          </div>
        </div>
      ))}
      <p>
        WG gives strength (F1) and durability (F2) a third each. Shock defence and recovery (F3 + F4)
        share the last third. F5 only controls entry.
      </p>
    </section>
  )
}

function Outcomes() {
  return (
    <section className="weight-books">
      <div className="row">
        <h2>Portfolio results after costs</h2>
        <small>Assumed fills · Permanent 8% halt · NAV starts at 100</small>
      </div>
      <table aria-label="Portfolio simulation by coverage and ranking weights">
        <thead>
          <tr>
            <th scope="col">Coverage</th>
            <th scope="col">Weights</th>
            <th scope="col">Net return</th>
            <th scope="col">
              Max <span>drawdown</span>
              <abbr title="Drawdown">DD</abbr>
            </th>
            <th scope="col">Sharpe</th>
            <th scope="col">Halt close</th>
          </tr>
        </thead>
        {minima.map((minimum) => (
          <tbody key={minimum}>
            {methods.map((method, i) => {
              const book = comparisons[minimum][method]
              const net = book.netPct
              // Fixed percentage scale from −12 to +28 for all four books.
              return (
                <tr key={method}>
                  {!i && (
                    <th scope="rowgroup" rowSpan={2}>
                      <strong>{minimum}/60</strong>
                      <small>{policy[minimum]}</small>
                    </th>
                  )}
                  <th scope="row">{method}</th>
                  <td className={tone(net)}>
                    <div className="weight-return">
                      <span aria-hidden="true">
                        <i
                          style={{
                            left: ((12 + Math.min(0, net)) / 40) * 100 + '%',
                            width: (Math.abs(net) / 40) * 100 + '%',
                          }}
                        />
                      </span>
                      {signed(net)}%
                    </div>
                  </td>
                  <td>{num(book.drawdownPct)}%</td>
                  <td>{num(book.sharpe)}</td>
                  <td>{when(book.halt)}</td>
                </tr>
              )
            })}
          </tbody>
        ))}
      </table>
      <div className="weight-spreads">
        <span>WG minus W0</span>
        {minima.map((minimum) => (
          <span key={minimum}>
            {minimum}/60{' '}
            <b className={tone(comparisons[minimum].spreadPp)}>{pp(comparisons[minimum].spreadPp)}</b>
          </span>
        ))}
      </div>
    </section>
  )
}

// Shared scale with a visible margin around zero on both rows.
const bpPosition = (bp: number) => ((bp + 8) / 68) * 100 + '%'
function Selection() {
  return (
    <section className="weight-lift">
      <h2>Did the stock picks improve?</h2>
      <p>
        WG minus W0 over five sessions on the same {gap.matchedDates} complete dates, after limits and
        fees.
      </p>
      <div className="row">
        <small>Mean lift</small>
        <small>95% HAC interval</small>
      </div>
      {minima.map((minimum) => {
        const {
          liftBp,
          liftHacBp: [lo, hi],
        } = comparisons[minimum]
        return (
          <div key={minimum} className="lift-estimate">
            <div>
              <strong>{minimum}/60</strong>
              <b>{signed(liftBp)} bp</b>
              <span>{interval([lo, hi])}</span>
            </div>
            <div className="lift-range" aria-hidden="true">
              <i style={{ left: bpPosition(lo), right: 'calc(100% - ' + bpPosition(hi) + ')' }} />
              <b style={{ left: bpPosition(liftBp) }} />
              <span style={{ left: bpPosition(0) }}>0</span>
            </div>
          </div>
        )
      })}
      <p>
        Both intervals include zero. The apparent lift is uncertain. This test ignores sizing, stops and
        halts.
      </p>
    </section>
  )
}

const trigger = dateLabel(comparisons[58].WG.halt, true)
const stages = [
  {
    label: 'Extra investments',
    value: signed(gap.extraNetNav) + ' NAV',
    caption:
      '58/60 invested on ' + gap.extraInvestments + ' extra dates before the halt. Both lost money.',
    explanation: (
      <>
        The two WG books ranked the same stocks in the same order on all {gap.identicalAdmissions} shared
        admissions through the halt. On shared investments 58/60 lost {num(gap.commonOffsetNav, 4)} NAV
        less, partly offsetting the extra loss.
      </>
    ),
  },
  {
    label: 'Halt close',
    value: num(gap.atHalt[58].close) + ' NAV',
    caption: '58/60 crossed the loss limit on ' + trigger + '.',
    explanation: (
      <>
        The two extra losses left 58/60 closer to the {gap.haltLine} halt line. It fell from{' '}
        {num(gap.atHalt[58].before)} to {num(gap.atHalt[58].close)}. Strict lost more that day, from{' '}
        {num(gap.atHalt[60].before)} to {num(gap.atHalt[60].close)}, but stayed above the line.
      </>
    ),
  },
  {
    label: 'After liquidation',
    value: gap.laterStrictInvestments + ' vs 0',
    caption: 'Later investments by portfolio. 58/60 remained in cash.',
    explanation: (
      <>
        The lead grew {num(gap.liquidationPp, 4)} points through liquidation on{' '}
        {dateLabel(gap.liquidation, true)} and {num(gap.afterLiquidationPp, 4)} more while 58/60 held
        cash. We cannot tell what a restart would have earned.
      </>
    ),
  },
]
function Divergence() {
  const [stage, select] = useState(stages[1])
  return (
    <section className="weight-gap">
      <div className="row">
        <h2>When did the {num(gap.terminalPp)}-point gap emerge?</h2>
        <small>WG only · 60/60 minus 58/60</small>
      </div>
      <div className="gap-share">
        <strong>
          ≈{num(afterHaltShare * 100, 0)}% <span>after the halt</span>
        </strong>
        <div>
          <div className="gap-track" aria-hidden="true">
            <i style={{ width: afterHaltShare * 100 + '%' }} />
          </div>
          <div className="row">
            <span>{pp(gap.throughHaltPp)} through halt</span>
            <span>{pp(afterHaltPp)} after halt</span>
          </div>
        </div>
      </div>
      <div className="gap-stages" role="group" aria-label="Inspect the WG coverage gap">
        {stages.map((s, i) => (
          <button
            key={s.label}
            onClick={() => select(s)}
            aria-pressed={stage === s}
            aria-label={s.label}
            aria-describedby={'stage-fact-' + i}
          >
            <span>{s.label}</span>
            <span id={'stage-fact-' + i}>
              <b className={i < 2 ? 'loss' : ''}>{s.value}</b>
              {s.caption}
            </span>
            <ChevronDown aria-hidden="true" />
          </button>
        ))}
      </div>
      <p role="status">{stage.explanation}</p>
    </section>
  )
}

export function GroupWeighting() {
  return (
    <>
      <div className="weight-study">
        <div className="panel weight-row">
          <Votes />
          <Outcomes />
        </div>
        <div className="panel weight-row">
          <Selection />
          <Divergence />
        </div>
      </div>
      <details className="panel weight-method">
        <summary>How coverage, weighting and uncertainty were measured</summary>
        <p>
          F1 needs 60 aligned stock and market returns in 60 sessions under the strict rule. The
          sensitivity accepts at least 58, still including today. That opened additional trading dates.
          W0 is the original Fortitude baseline. The fixed coefficients for F1 through F4 are{' '}
          {votes.W0.join(', ')} for W0 and {votes.WG.join(', ')} for WG. They apply only to ranking.
        </p>
        <p>
          The separate five-session test measures ten equal slots on admitted dates with complete
          endpoints for all four baskets under both policies. It includes opportunities after halts. HAC
          intervals account for dependence across dates using four lags.
        </p>
        <p>
          Continuous portfolios use ATR sizing, the simple gate and assumed fills. Sharpe uses adjacent
          confirmed daily returns, a zero risk-free rate and 252 sessions per year. Adjusted daily WG
          minus W0 spreads also have 95% intervals spanning zero (20 lags). Strict{' '}
          {interval(comparisons[60].adjustedDailyHacBp, 3)}, sensitivity{' '}
          {interval(comparisons[58].adjustedDailyHacBp, 3)}.
        </p>
        <p>
          Differences use the published precision before display rounding. The rounded parts can differ
          from the total by 0.01 points. One NAV unit equals one percentage point of starting capital.
          The timing split describes these two simulated books only. It cannot establish a lasting
          advantage or estimate the effect of restarting.
        </p>
      </details>
    </>
  )
}
