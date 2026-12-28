import { ArrowRight, Eye, ShieldAlert, TrendingDown } from 'lucide-react'
import { num, pct, tone } from '../math/format'
import { Metric, Row } from '../ui/base'
import { active, comparators, fees, slips, key, primary, minima } from './settings'
import type { Portfolio, Scenario, Book } from './portfolio'
import type { Setting, Active } from './settings'
import { choiceLabel, names, net, pp, ratio, when } from './presentation'
import { Months } from './Performance'
import { SaleTiming } from './LossReview'

function TimingNote({ data }: { data: Portfolio }) {
  const early = data.scenario(primary).books.O4
  const later = data.scenario({ ...primary, execution: '09:25' }).books.O4
  return (
    <>
      <strong>O4 · Unstable timing.</strong> Removing F4 returned{' '}
      <b className="loss">{net(early.net_return)}</b> at 09:20 and{' '}
      <b className="gain">{net(later.net_return)}</b> at 09:25. The later book never halted. Only the
      execution time changed.
    </>
  )
}

function Interpretation({ data }: { data: Portfolio }) {
  return (
    <div className="audit-reading">
      <small>A3E review · Fixed 60/60 · ATR · 20 bp per side · zero slippage</small>
      <div className="sim-notes">
        <p>
          <strong>F − B · 09:20.</strong> <SaleTiming /> Terminal returns cannot isolate stock selection.
        </p>
        <p>
          <TimingNote data={data} />
        </p>
      </div>
    </div>
  )
}

type Context = { scenario: Scenario; data: Portfolio }
type Inspect = (arm: Active) => void

function spread(s: Scenario, a: Active) {
  const comparator = comparators.find((k) => k === a)
  if (!comparator) return a === 'F' ? 'Base' : '—'
  const v = s.difference[`F-${comparator}_pp`]
  return <span className={tone(v)}>{pp(v)}</span>
}
function Passive({ book: b, data }: { book: Book; data: Portfolio }) {
  return (
    <details className="panel pad passive">
      <summary>BH10 · Passive context only · {b.end_positions} open holdings</summary>
      <p>
        The first ten stable keys were held without reselection or active exits. Concentration,
        survivorship and unverified price adjustments make this arbitrary basket unsuitable as an
        investable benchmark.
      </p>
      <div className="pair-stats">
        <Row label="Terminal mark">{num(b.end_nav)}</Row>
        <Row label="Largest terminal weight">{pct(b.passive_max_end_weight)}</Row>
        <Row label="Net change">{net(b.net_return)}</Row>
        <Row label="Confirmed drawdown">{pct(b.max_drawdown)}</Row>
        <Row label="Stale days">{b.stale_days}</Row>
        <Row label="Mean exposure">{pct(b.mean_exposure)}</Row>
        <Row label="Fees · NAV">{num(b.fees, 4)}</Row>
        <Row label="Slippage · NAV">{num(b.slippage, 4)}</Row>
      </div>
      <Months data={data} book={b} />
    </details>
  )
}
export function Strategies({ scenario: s, data, inspect }: Context & { inspect: Inspect }) {
  return (
    <>
      <section className="panel pad compare-books">
        <div className="row">
          <h2>Which portfolios finished ahead?</h2>
          <small>Net over full period · F minus each arm in percentage points</small>
        </div>
        <div className="tablewrap" tabIndex={0}>
          <table aria-label="Historical matched books">
            <thead>
              <tr>
                {[
                  'Strategy',
                  'End NAV',
                  'Net',
                  'F minus',
                  'CAGR',
                  'Vol.',
                  'Sharpe',
                  'Max DD',
                  'Exposure',
                  'Fees¹',
                  'Slip¹',
                  'Halt',
                ].map((h) => (
                  <th scope="col" key={h}>
                    {h}
                  </th>
                ))}
              </tr>
            </thead>
            <tbody>
              {active.map((a) => {
                const b = s.books[a]
                return (
                  <tr key={a} data-arm={a}>
                    <th scope="row">
                      <button aria-label={'Inspect ' + choiceLabel(a)} onClick={() => inspect(a)}>
                        <b>{a}</b>
                        {names[a]}
                        <Eye />
                      </button>
                    </th>
                    <td>{num(b.end_nav)}</td>
                    <td className={tone(b.net_return)}>{net(b.net_return)}</td>
                    <td>{spread(s, a)}</td>
                    <td>{net(b.cagr)}</td>
                    <td>{pct(b.volatility)}</td>
                    <td>{ratio(b.sharpe)}</td>
                    <td>{pct(b.max_drawdown)}</td>
                    <td>{pct(b.mean_exposure)}</td>
                    <td>{num(b.fees)}</td>
                    <td>{num(b.slippage)}</td>
                    <td>{when(b.halt)}</td>
                  </tr>
                )
              })}
            </tbody>
          </table>
        </div>
        <small>
          ¹ NAV units. Exposure averages confirmed closes. A dash indicates no published F difference.
          Select a strategy for risk, trades and all 65 months.
        </small>
      </section>
      <Interpretation data={data} />
      <small>
        MG gates conventional momentum. R matches F under the simple rule. O5 matches U. O1 removes the
        F1 screen and vote. O2–O4 keep the shortlist.
      </small>
      {s.books.BH10 && <Passive book={s.books.BH10} data={data} />}
    </>
  )
}

function Execution({ b }: { b: Book }) {
  return (
    <details className="panel pad trade-details">
      <summary>Execution and accounting detail · {b.arm}</summary>
      <div className="pair-stats">
        <Row label="Selected slots / missing ATR">
          {b.selected} / {b.no_atr}
        </Row>
        <Row label="Ordered / invested cohorts">
          {b.ordered_cohorts} / {b.invested_cohorts}
        </Row>
        <Row label="Missing entry prints / over limit">
          {b.missing_entry} / {b.over_limit}
        </Row>
        <Row label="Unfunded / no slot">
          {b.unfunded} / {b.no_slot}
        </Row>
        <Row label="Forced cancellations / pending skips">
          {b.forced_cancel} / {b.pending_skip}
        </Row>
        <Row label="Buys / rolls / sell fills">
          {b.buys} / {b.rolls} / {b.sells}
        </Row>
        <Row label="Scheduled / trims / stops / halt sales">
          {b.scheduled} / {b.trim} / {b.stop} / {b.halt_sale}
        </Row>
        <Row label="Profitable sales / win rate">
          {b.wins} / {pct(b.sell_win_rate)}
        </Row>
        <Row label="Stop touches">{b.touches}</Row>
        <Row label="Orders skipped on stale closes">{b.stale_skip}</Row>
        <Row label="Terminal cash / positions">
          {num(b.end_cash, 4)} / {b.end_positions}
        </Row>
        <Row label="Unresolved positions / broken identities">
          {b.unresolved} / {b.broken}
        </Row>
        <Row label="Two-sided turnover">{num(b.turnover)} × initial NAV</Row>
        <Row label="Fees / slippage · NAV">
          {num(b.fees, 4)} / {num(b.slippage, 4)}
        </Row>
      </div>
    </details>
  )
}
export function RiskReview({
  data,
  scenario: s,
  arm,
  inspect,
}: Context & { arm: Active; inspect: Inspect }) {
  const b = s.books[arm]
  const gated = !['U', 'M', 'O5'].includes(arm)
  const { gates: g } = data.audit.coverage[b.minimum]
  return (
    <>
      <div className="row risk-heading">
        <h2>What happened at the risk limit?</h2>
        <select
          aria-label="Risk portfolio"
          value={arm}
          onChange={(e) => inspect(active[e.target.selectedIndex])}
        >
          {active.map((a) => (
            <option value={a} key={a}>
              {choiceLabel(a)}
            </option>
          ))}
        </select>
      </div>
      <div className="risk-columns">
        <section className="panel pad">
          <h3>
            <ShieldAlert /> Confirmed close
          </h3>
          <h2 className={b.halt ? 'loss' : 'gain'}>{b.halt ? 'Halt · ' + when(b.halt) : 'No halt'}</h2>
          <Row label="Maximum confirmed drawdown" cls="loss">
            {pct(b.max_drawdown)}
          </Row>
          <Row label="Sales due to halt">{b.halt_sale}</Row>
          <Row label="Blocked exit holding-days">{b.blocked_exit_days}</Row>
          <Row label="Terminal net" cls={tone(b.net_return)}>
            {net(b.net_return)}
          </Row>
          <p>
            At 8% below a confirmed peak the book stops taking risk. Sales start at the next session’s
            designated time. Gaps, costs and delayed exits can deepen losses before liquidation. There is
            no restart.
          </p>
        </section>
        <section className="panel pad">
          <h3>Stops and loss budgets</h3>
          <h2>
            {b.stop_overruns} of {b.stop} stops overran
          </h2>
          <Row label="Stop shortfall · before fees">{num(b.stop_shortfall, 4)} NAV</Row>
          <Row label="Loss-budget breaches">
            {b.loss_breaches} / {b.sells} sales
          </Row>
          <Row label="Targets over 0.5% budget">{b.planned_above_budget}</Row>
          <Row label="Mean invested exposure">{pct(b.mean_exposure)}</Row>
          <p>
            A touch queues a sale at the next traded close. An overrun measures the slipped price against
            the stop. A breach compares a realised loss with the budget allocated to that sale.
          </p>
        </section>
        <section className="panel pad">
          <h3>Missing observations</h3>
          <h2>{b.stale_days} unconfirmed closes</h2>
          <Row label="Missing holding marks">{b.stale_marks}</Row>
          <Row label="Unsupported held bars">{num(b.missing_held_bars, 0)}</Row>
          <Row label="Adjacent confirmed returns">{num(b.daily_pairs, 0)}</Row>
          <Row label="Held days with unresolved hours">{b.unresolved_clock_days_held}</Row>
          <p>
            Stale marks carry internally. They cannot set peaks, confirm halts or admit fresh orders.
            Missing bars can conceal a touch or a deeper trough.
          </p>
          {b.nav && b.stale_days > 0 && (
            <small>
              {b.nav.flatMap((v, i) => (v === null ? [when(data.calendar[i])] : [])).join(' · ')}
            </small>
          )}
        </section>
      </div>
      <section className="panel pad opportunity">
        <div>
          <h3>Opportunities after the halt</h3>
          <p>
            {b.halt ? (
              <>
                <strong>{b.halt_skip}</strong> eligible panels were skipped after the halt. Their
                foregone portfolio P&amp;L is unknown.
              </>
            ) : (
              'This book did not halt.'
            )}{' '}
            {gated
              ? 'This arm requires simple admission.'
              : 'This arm still requires current market evidence.'}
          </p>
        </div>
        <div>
          <small>Before the portfolio halt rule · {b.minimum}/60 panels</small>
          <div className="gate-counts">
            <Metric label="Admitted">{g.ADMIT}</Metric>
            <Metric label="Vetoed">{g.DISCRETIONARY_BLOCK}</Metric>
            <Metric label="No market input">{g.MISSING_CURRENT_MARKET}</Metric>
            <Metric label="Short history">{g.INSUFFICIENT_HISTORY}</Metric>
          </div>
        </div>
      </section>
      <Execution b={b} />
      <Cohorts data={data} minimum={b.minimum} />
      <Months data={data} book={b} />
    </>
  )
}

export function CostStress({
  data,
  scenario: s,
  choose,
}: Context & { choose: (setting: Setting) => void }) {
  const pairs = fees.flatMap((fee_bp) =>
    slips.map((slippage_bp) => data.scenario({ ...s.setting, fee_bp, slippage_bp })),
  )
  const range = Math.max(...pairs.map((t) => Math.abs(t.books.F.net_return)))
  return (
    <>
      <section className="panel pad cost-matrix">
        <div className="row">
          <h2>How sensitive are returns to costs?</h2>
          <small>
            {s.setting.minimum}/60 · {s.setting.execution} IST · {s.setting.sizing} · Each side charged
            independently
          </small>
        </div>
        <div className="tablewrap" tabIndex={0}>
          <table aria-label="Cost stress results">
            <thead>
              <tr>
                {[
                  'Fee / slip',
                  'Net return',
                  'End NAV',
                  'Fees¹',
                  'Slip¹',
                  'Exposure',
                  'F − B',
                  'F − M',
                  'F − U',
                  'Halt',
                ].map((h) => (
                  <th key={h}>{h}</th>
                ))}
              </tr>
            </thead>
            <tbody>
              {pairs.map((t) => {
                const b = t.books.F
                return (
                  <tr key={key(b)} className={key(b) === key(s.setting) ? 'selected-cost' : ''}>
                    <th scope="row">
                      <button className="link" onClick={() => choose(t.setting)}>
                        {b.fee_bp} / {b.slippage_bp} bp <ArrowRight />
                      </button>
                    </th>
                    <td className="loss">
                      <div className="stress-bar">
                        <span aria-hidden>
                          <i style={{ width: (100 * Math.abs(b.net_return)) / range + '%' }} />
                        </span>
                        {net(b.net_return)}
                      </div>
                    </td>
                    <td>{num(b.end_nav)}</td>
                    <td>{num(b.fees, 4)}</td>
                    <td>{num(b.slippage, 4)}</td>
                    <td>{pct(b.mean_exposure)}</td>
                    <td>{spread(t, 'B')}</td>
                    <td>{spread(t, 'M')}</td>
                    <td>{spread(t, 'U')}</td>
                    <td>{when(b.halt)}</td>
                  </tr>
                )
              })}
            </tbody>
          </table>
        </div>
        <small>
          ¹ Costs in NAV units. Spreads in percentage points. Each bar shows the magnitude of a loss.
          Select a fee / slip pair to open its published book.
        </small>
      </section>
      <div className="sim-notes">
        <p>
          <strong>Why costs can move in either direction.</strong> Each run has its own trades and halt
          date. An earlier halt can reduce turnover and cumulative fees even at a higher rate.
        </p>
        <p>
          <strong>{s.setting.sizing} sizing.</strong>{' '}
          {s.setting.sizing === 'ATR'
            ? 'The risk ceiling and 10% capital cap both constrain quantity.'
            : 'Ten equal slots retain two-ATR stops but omit the sizing risk cap.'}{' '}
          This F book had {s.books.F.planned_above_budget} planned targets above its 0.5% budget.
        </p>
      </div>
    </>
  )
}
export function Verdict({
  data,
  explore,
  weighting,
}: {
  data: Portfolio
  weighting: () => void
  explore: (n: Setting['minimum']) => void
}) {
  const runs = Array.from(data.scenarios.values())
  const matched = minima.map((minimum) => data.scenario({ ...primary, minimum }))
  const atr = runs.filter((s) => s.setting.sizing === 'ATR')
  const losses = runs.filter((s) => s.books.F.net_return < 0 && s.books.F.halt)
  return (
    <>
      <div className="conclusion-grid">
        <section className="panel pad">
          <h2>How often did Fortitude lose?</h2>
          <div className="finding loss">
            <TrendingDown />
            {losses.length} / {runs.length}
          </div>
          <p>
            F lost money and halted in every setting. These runs overlap. They cannot serve as
            independent evidence of a trading edge.
          </p>
          {(['B', 'M', 'U'] as const).map((a) => (
            <Row
              key={a}
              label={'F trailed ' + (a === 'U' ? 'ungated Fortitude' : names[a].toLowerCase())}
            >
              {atr.filter((s) => s.difference[`F-${a}_pp`] < 0).length} / {atr.length} ATR
            </Row>
          ))}
        </section>
        <section className="panel pad o3">
          <h2>Does removing shock defence help?</h2>
          <p>
            O3 drops F3 while keeping the positive F1 shortlist. Changing the valid-pair requirement
            reverses the result.
          </p>
          <div className="o3-books">
            {matched.map(({ books: { O3: b } }) => (
              <button key={b.minimum} onClick={() => explore(b.minimum)}>
                <span>
                  O3 · {b.minimum}/60 <ArrowRight />
                </span>
                <b className={tone(b.net_return)}>{net(b.net_return)}</b>
                <span>{b.halt ? 'Halted ' + when(b.halt) : 'No halt'}</span>
                <span>{pct(b.mean_exposure)} mean exposure</span>
              </button>
            ))}
          </div>
          <small>
            Coverage changes eligible names, trading dates and time in cash. This comparison cannot
            isolate F3’s contribution or justify dropping the factor.
          </small>
        </section>
      </div>
      <Interpretation data={data} />
      <div className="sim-notes">
        <p>
          <strong>Two separate questions.</strong> Gross diagnostics compare pre-gate choices over five
          sessions. The simulation follows whole books through assumed fills, costs, stops and halts.
        </p>
        <p>
          <strong>Development only.</strong> Historical membership, distributions, split adjustments and
          available depth are unverified. The pool is provisional and unranked. These results do not
          establish investability or positive alpha.
        </p>
      </div>
      <div className="research-hold">
        <strong>Separate development studies</strong>
        <button className="secondary" onClick={weighting}>
          Compare equal and group weights <ArrowRight />
        </button>
        <button disabled>Bounded recovery</button>
        <small>Recovery results unavailable.</small>
      </div>
    </>
  )
}
function Cohorts({ data, minimum }: { data: Portfolio; minimum: Setting['minimum'] }) {
  const rows = data.endpoints.filter((r) => r.minimum === minimum)
  function sample(arm: Active) {
    const row = rows.find((r) => r.arm === arm)!
    return row.complete + ' of ' + row.eligible
  }
  return (
    <details className="panel pad cohort-check">
      <summary>Separate five-session test · {minimum}/60 · Includes eligible dates after a halt</summary>
      <p>
        Fixed at 09:20 IST with 20 bp fees per side, zero slippage and ten equal slots. This diagnostic
        examines all eligible dates, including dates after a halt. Missing endpoints exclude the whole
        cohort. Over-limit slots stay in cash.
      </p>
      <p>
        These averages omit stops, ATR sizing, netting and funding interactions. They cannot measure the
        gain or loss from continuing the portfolio after a halt. The other setting controls apply only to
        the continuous books.
      </p>
      <div className="tablewrap" tabIndex={0}>
        <table aria-label="Separate C3C five-session observations">
          <thead>
            <tr>
              {['Arm', 'Eligible', 'Complete', 'Missing', 'Limit rejects', 'Mean net'].map((s) => (
                <th key={s}>{s}</th>
              ))}
            </tr>
          </thead>
          <tbody>
            {rows.map((r) => (
              <tr key={r.arm}>
                <th scope="row">{choiceLabel(r.arm)}</th>
                <td>{r.eligible}</td>
                <td>{r.complete}</td>
                <td>{r.missing}</td>
                <td>{r.limit_rejects}</td>
                <td className={tone(r.mean_net)}>{net(r.mean_net, 3)}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <p className="cohort-note">
        <strong>Different measurement dates.</strong> F and B use admitted dates only ({sample('F')}{' '}
        complete). M and U include other dates ({sample('M')} complete), including vetoes and
        insufficient gate history. The reported means cover different dates. Use MG for conventional
        momentum on the admitted dates.
      </p>
    </details>
  )
}
