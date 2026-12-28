import { useState } from 'react'
import { ArrowRight } from 'lucide-react'
import { dateLabel, num, pct, signed, tone } from '../math/format'
import { Metric, Row, Segments } from '../ui/base'
import { key, fees, slips, times, minima, type Setting } from './settings'
import { net, pp, ratio, when } from './presentation'
import { arms, labels, inks, pairs, reference, type Strategy } from './validationSettings'
import type { ValidationData, SettingResult, ResultBook } from './validation'

type Views = {
  data: ValidationData
  current: SettingResult
  change: (s: Partial<Setting>) => void
  focus: Strategy
  choose: (s: Strategy) => void
}
const displayOrder = (data: ValidationData): readonly Strategy[] =>
  data.historical ? ['W0', 'WG', 'M', 'B', 'MG'] : arms
const delta = (value: number | null) => (value === null ? 'Unavailable' : pp(value))
const available = (b: ResultBook) => b.status !== 'unresolved'
const tag = (b: ResultBook) =>
  b.status === 'unresolved' ? 'Unresolved' : b.status === 'partial_marks' ? 'Provisional' : null
const policy = (minimum: number) => (minimum === 60 ? 'Strict' : 'Sensitivity')
function Arm({ arm }: { arm: Strategy }) {
  return (
    <span className="validation-arm">
      <b style={{ color: inks[arm] }}>{arm}</b>
      {labels[arm]}
    </span>
  )
}
function Heatmap({ data, current, choose, focus }: Views) {
  const years = [...new Set(data.months.map((m) => m.slice(0, 4)))]
  const [year, select] = useState(years[0])
  const [column, move] = useState(0)
  const columns = data.months.map((m, i) => ({ m, i })).filter(({ m }) => m.startsWith(year))
  const index = columns[column]?.i ?? columns[0].i
  const book = current.books[focus]
  function detail(b: ResultBook, i: number) {
    return (
      b.arm +
      ' · ' +
      dateLabel(data.months[i] + '-01', true).slice(3) +
      ' · ' +
      (b.monthly_return[i] === null
        ? 'Unavailable'
        : net(b.monthly_return[i], 3) + ' / ' + signed(b.monthly_pnl[i]!, 3) + ' NAV')
    )
  }
  return (
    <section className="panel pad heat-panel">
      <div className="row">
        <h2>Which months drove the result?</h2>
        <div className="inline">
          <small>Monthly net return</small>
          <Segments items={years} value={year} set={select} label="Return year" />
        </div>
      </div>
      <div className="tablewrap" tabIndex={0}>
        <table aria-label="Monthly return heatmap">
          <thead>
            <tr>
              <th>Book</th>
              {columns.map(({ m }) => (
                <th key={m}>{dateLabel(m + '-01').slice(3)}</th>
              ))}
            </tr>
          </thead>
          <tbody>
            {displayOrder(data).map((arm) => {
              const b = current.books[arm]
              return (
                <tr key={arm}>
                  <th scope="row" style={{ color: inks[arm] }}>
                    {arm}
                  </th>
                  {columns.map(({ i, m }, j) => {
                    const r = b.monthly_return[i]
                    return (
                      <td key={m}>
                        <button
                          className={r === null ? 'unobserved' : tone(r)}
                          aria-pressed={focus === arm && i === index}
                          aria-label={detail(b, i)}
                          title={detail(b, i)}
                          style={
                            r
                              ? {
                                  background:
                                    'color-mix(in srgb, currentColor ' +
                                    Math.min(37, 8 + Math.abs(r) * 650) +
                                    '%, transparent)',
                                }
                              : undefined
                          }
                          onClick={() => {
                            choose(arm)
                            move(j)
                          }}
                        >
                          {r === null ? 'N/A' : net(r, 2)}
                        </button>
                      </td>
                    )
                  })}
                </tr>
              )
            })}
          </tbody>
        </table>
      </div>
      <div className="row">
        <strong className="mono" role="status">
          {detail(book, index)}
        </strong>
        <small>
          All months · {book.positive_months} up · {book.flat_months} flat · {book.negative_months} down
          · {book.missing_months} N/A · {book.target_months} / {book.measured_months} reached 1% · Cash
          included
        </small>
      </div>
    </section>
  )
}

function FeeStrip({ data, current, change }: Pick<Views, 'data' | 'current' | 'change'>) {
  return (
    <div className="fee-strips" role="group" aria-label="WG profit by fee">
      {fees.map((fee) => {
        // Ordered by coverage, clock, then slippage. The 12 observations share the same period.
        const rows = minima.flatMap((minimum) =>
          times.flatMap((execution) =>
            slips.map((slippage_bp) =>
              data.scenario({ ...reference, minimum, execution, fee_bp: fee, slippage_bp }),
            ),
          ),
        )
        const wins = rows.filter((r) => (r.books.WG.net_return ?? 0) > 0).length
        return (
          <button
            key={fee}
            aria-pressed={current.setting.fee_bp === fee}
            onClick={() => change({ fee_bp: fee })}
            title={'Apply ' + fee + ' bp per side, keeping coverage, time and slippage fixed'}
          >
            <span>
              {fee} bp fee{' '}
              <strong>
                {wins}/{rows.length} profitable
              </strong>
            </span>
            <span className="win-cells" aria-hidden>
              {rows.map((row) => (
                <i
                  key={key(row.setting)}
                  className={tone(row.books.WG.net_return) + (row === current ? ' here' : '')}
                />
              ))}
            </span>
          </button>
        )
      })}
    </div>
  )
}

function verdict(s: SettingResult) {
  if (s.lift === null) return 'Comparison withheld'
  const net = s.books.WG.net_return!
  if (s.profitableImprovement) return 'WG gained and beat W0'
  if (s.lift > 0) return net < 0 ? 'WG lost less than W0' : 'WG broke even and led W0'
  if (s.lift === 0) return 'Both books finished level'
  return net > 0 ? 'WG gained but trailed W0' : 'WG trailed W0 without a gain'
}
export function PerformanceReview(props: Views & { risk: () => void }) {
  const { data, current: s, change, focus, choose, risk } = props
  const maxNet = Math.max(0.0001, ...arms.map((a) => Math.abs(s.books[a].net_return ?? 0)))
  return (
    <>
      <div className="comparison-grid">
        <section className="panel pad strategy-ledger">
          <div className="row">
            <h2>Five strategies after costs</h2>
            <button className="link" onClick={risk}>
              Inspect {focus} risk <ArrowRight />
            </button>
          </div>
          <div className="tablewrap" tabIndex={0}>
            <table aria-label="Five-strategy comparison">
              <thead>
                <tr>
                  {['Strategy', 'End NAV', 'Net', 'Max DD', 'Sharpe', 'Exposure', 'Fees¹', 'Slip¹'].map(
                    (h) => (
                      <th key={h}>{h}</th>
                    ),
                  )}
                </tr>
              </thead>
              <tbody>
                {displayOrder(data).map((a) => {
                  const b = s.books[a]
                  return (
                    <tr className={focus === a ? 'selected' : ''} key={a}>
                      <th scope="row">
                        <button onClick={() => choose(a)} aria-pressed={focus === a}>
                          <Arm arm={a} />
                        </button>
                        {tag(b) && (!data.historical || !available(b)) && (
                          <small className="amber">{tag(b)}</small>
                        )}
                      </th>
                      <td>{available(b) ? ratio(b.end_nav) : 'Withheld'}</td>
                      <td className={tone(b.net_return)}>
                        {data.historical && b.net_return !== null && (
                          <span className="net-bar" aria-hidden>
                            <i
                              style={{
                                left: (b.net_return < 0 ? 50 + (49 * b.net_return) / maxNet : 50) + '%',
                                width: (49 * Math.abs(b.net_return)) / maxNet + '%',
                              }}
                            />
                          </span>
                        )}
                        {net(b.net_return)}
                      </td>
                      <td>{pct(b.max_drawdown)}</td>
                      <td>{ratio(b.sharpe)}</td>
                      <td>{pct(b.mean_exposure)}</td>
                      <td>{num(b.fees, 3)}</td>
                      <td>{num(b.slippage, 3)}</td>
                    </tr>
                  )
                })}
              </tbody>
            </table>
          </div>
          <small>
            ¹ NAV units · Max DD uses confirmed closes.{' '}
            {data.historical
              ? 'All five portfolios are provisional due to missing marks.'
              : 'Provisional books include missing marks.'}
          </small>
        </section>
        <aside className="panel pad validation-outcome" aria-live="polite">
          <h2>
            {verdict(s)}
            {!data.historical && s.status === 'provisional' ? ' · Provisional' : ''}
          </h2>
          {data.historical ? (
            <div className="relative-gap">
              <div>
                <small>WG minus W0</small>
                <strong className={tone(s.lift)}>{delta(s.lift)}</strong>
              </div>
              <div>
                <small>WG minus momentum</small>
                <strong className={tone(s.momentumLift)}>{delta(s.momentumLift)}</strong>
              </div>
            </div>
          ) : (
            <div className="validation-lead">
              <b className={tone(s.lift)}>{delta(s.lift)}</b>
              <span>WG minus W0</span>
            </div>
          )}
          <div className="policy-head">
            <small>Coverage</small>
            <small>W0</small>
            <small>WG</small>
            <small>Lift</small>
          </div>
          {minima.map((minimum) => {
            const row = data.scenario({ ...s.setting, minimum })
            return (
              <button
                key={minimum}
                className="policy-line"
                aria-pressed={minimum === s.setting.minimum}
                onClick={() => change({ minimum })}
              >
                <span>{minimum}/60</span>
                <span>{available(row.books.W0) ? net(row.books.W0.net_return) : 'N/A'}</span>
                <span>{available(row.books.WG) ? net(row.books.WG.net_return) : 'N/A'}</span>
                <span className={tone(row.lift)}>{row.lift === null ? 'N/A' : delta(row.lift)}</span>
              </button>
            )
          })}
          {data.historical ? (
            <FeeStrip {...props} />
          ) : (
            <p>
              W0 gives each rank ¼. WG gives strength and durability ⅓ each. Shock defence and recovery
              share the last third. F5 controls entry.
            </p>
          )}
        </aside>
      </div>
      <Heatmap {...props} />
    </>
  )
}

const metrics = ['WG − W0', 'WG − M', ...arms] as const
const costs = fees.flatMap((fee_bp) => slips.map((slippage_bp) => ({ fee_bp, slippage_bp })))
export function Robustness({ data, current, change, inspect }: Views & { inspect: () => void }) {
  const [metric, show] = useState<(typeof metrics)[number]>(data.historical ? 'WG' : 'WG − W0')
  const rows = [...data.scenarios.values()]
  const support = rows.filter((r) => r.profitableImprovement !== null)
  const wins = support.filter((r) => r.profitableImprovement).length
  const score = (s: SettingResult) =>
    metric === 'WG − W0' ? s.lift : metric === 'WG − M' ? s.momentumLift : s.books[metric].net_return
  const display = (s: SettingResult) =>
    metric === 'WG − W0' || metric === 'WG − M' ? delta(score(s)) : net(s.books[metric].net_return)
  const { minimum, execution } = current.setting
  return (
    <>
      <section className="panel pad stress-grid">
        <div className="row">
          <h2>Where does the result hold up?</h2>
          <Segments label="Matrix metric" items={metrics} value={metric} set={show} />
        </div>
        <p>
          WG made money and beat W0 in{' '}
          <strong>
            {wins} of {support.length}
          </strong>{' '}
          comparable settings.{' '}
          {rows.length > support.length && `${rows.length - support.length} unavailable. `}
          These settings share one history.
        </p>
        <div className="tablewrap" tabIndex={0}>
          <table aria-label="Configuration robustness matrix">
            <thead>
              <tr>
                <th rowSpan={2}>Pairs · IST</th>
                {fees.map((f) => (
                  <th key={f} colSpan={3}>
                    {f} bp fee per side
                  </th>
                ))}
              </tr>
              <tr>
                {costs.map(({ fee_bp: f, slippage_bp: v }) => (
                  <th key={f + '-' + v}>{v} bp slip</th>
                ))}
              </tr>
            </thead>
            <tbody>
              {minima.flatMap((m) =>
                times.map((t) => (
                  <tr key={m + t}>
                    <th scope="row">
                      {m}/60 · {t}
                    </th>
                    {costs.map((c) => {
                      const s = data.scenario({ ...reference, minimum: m, execution: t, ...c })
                      const selected = key(current.setting) === key(s.setting)
                      const title =
                        m + '/60 · ' + t + ' · ' + c.fee_bp + ' fee · ' + c.slippage_bp + ' slip'
                      return (
                        <td key={key(s.setting)}>
                          <button
                            className={tone(score(s))}
                            onClick={() => change(s.setting)}
                            aria-pressed={selected}
                            title={title}
                            aria-label={title + ' · ' + display(s)}
                          >
                            {key(reference) === key(s.setting) && '★ '}
                            {display(s)}
                          </button>
                        </td>
                      )
                    })}
                  </tr>
                )),
              )}
            </tbody>
          </table>
        </div>
        <small>
          ★ Primary · Select any cell to inspect the same configuration across views. Lift is in
          percentage points.
        </small>
      </section>
      <section className="panel pad cost-comparison">
        <div className="row">
          <h2>How sensitive is WG to costs?</h2>
          {data.historical && (
            <span className="cost-shift">
              {fees.map((fee) => {
                const subset = rows.filter((s) => s.setting.fee_bp === fee)
                return (
                  <span key={fee}>
                    {fee} bp ·{' '}
                    <b>
                      {subset.filter((s) => (s.books.WG.net_return ?? 0) > 0).length}/{subset.length}
                    </b>{' '}
                    profitable
                  </span>
                )
              })}
            </span>
          )}
          <button className="link" onClick={inspect}>
            Open selected books <ArrowRight />
          </button>
        </div>
        <div className="tablewrap" tabIndex={0}>
          <table aria-label="Cost sensitivity">
            <thead>
              <tr>
                {[
                  'Fee + slip',
                  'W0 net',
                  'WG net',
                  'Lift',
                  'Fees · NAV',
                  'Slip · NAV',
                  'Turnover',
                  'WG halt',
                ].map((v) => (
                  <th key={v}>{v}</th>
                ))}
              </tr>
            </thead>
            <tbody>
              {costs.map((c) => {
                const s = data.scenario({ ...reference, minimum, execution, ...c })
                const b = s.books.WG
                return (
                  <tr key={key(s.setting)} className={s === current ? 'selected' : ''}>
                    <th>
                      <button onClick={() => change(c)}>
                        {c.fee_bp} + {c.slippage_bp} bp
                      </button>
                    </th>
                    <td>{net(s.books.W0.net_return)}</td>
                    <td className={tone(b.net_return)}>{net(b.net_return)}</td>
                    <td>{delta(s.lift)}</td>
                    <td>{num(b.fees, 3)}</td>
                    <td>{num(b.slippage, 3)}</td>
                    <td>{num(b.turnover)}×</td>
                    <td>{when(b.halt)}</td>
                  </tr>
                )
              })}
            </tbody>
          </table>
        </div>
        <small>
          Fixed at {minimum}/60 and {execution} IST · Each row uses the selected book’s reported costs
          and halt status.
        </small>
      </section>
    </>
  )
}

export function RiskAndHalt({ data, current: s, focus, choose }: Views) {
  const { split, books } = s
  const b = books[focus]
  const scale = Math.max(0.1, ...arms.map((a) => Math.ceil(-(books[a].max_drawdown ?? 0) * 100) / 100))
  const halted = arms.filter((a) => books[a].halt).length
  return (
    <>
      <div className="comparison-grid risk-books">
        <section className="panel pad dd-bars">
          <div className="row">
            <h2>How far did the books fall?</h2>
            <strong>{halted} of 5 halted</strong>
          </div>
          <p>Worst confirmed drawdown from peak. The dashed line marks the 8% closing halt.</p>
          <div role="group" aria-label="Maximum drawdown by strategy">
            <div className="dd-line">
              <small>Book</small>
              <small className="dd-scale">
                <span>0%</span>
                <span>{pct(-scale, 0)}</span>
              </small>
              <small>Worst</small>
              <small>Halt close</small>
            </div>
            {displayOrder(data).map((arm) => {
              const row = books[arm]
              const dd = row.max_drawdown
              return (
                <button
                  key={arm}
                  className="dd-line"
                  aria-pressed={focus === arm}
                  onClick={() => choose(arm)}
                >
                  <Arm arm={arm} />
                  <span className="dd-track" aria-hidden>
                    {dd !== null && (
                      <i style={{ width: (-dd / scale) * 100 + '%', background: inks[arm] }} />
                    )}
                    <b style={{ left: 8 / scale + '%' }} />
                  </span>
                  <span className={row.halt ? 'loss' : ''}>{dd === null ? 'N/A' : pct(dd)}</span>
                  <span>{when(row.halt)}</span>
                </button>
              )
            })}
          </div>
          <small>
            Choose a row for risk details. The export contains no daily NAV series. Exact paths and
            recovery times are unknown.
          </small>
        </section>
        <aside className="panel pad halt-story">
          <div className="row">
            <h2>
              <Arm arm={focus} />
            </h2>
            <strong className={b.halt ? 'loss' : ''}>
              {b.halt ? 'Halted ' + when(b.halt) : 'No halt'}
            </strong>
          </div>
          <p>
            Once a confirmed close is down 8% from peak, new entries stop permanently. Sales start no
            earlier than the next session. Losses can deepen.
          </p>
          <div>
            <Row label="Mean exposure">{pct(b.mean_exposure)}</Row>
            <Row label="Invested cohorts">{b.invested_cohorts}</Row>
            <Row label="Confirmed daily pairs">
              {b.daily_pairs} / {data.sessions - 1}
            </Row>
            <Row label="Stale closes">
              {b.stale_days}
              {tag(b) && ' · ' + tag(b)}
            </Row>
            {data.historical && <Row label="Signals skipped after halt">{b.halt_skip}</Row>}
            <Row label="Stop overruns">{b.stop_overruns ?? 'Unavailable'}</Row>
            <Row label="Loss budget breaches">{b.loss_breaches ?? 'Unavailable'}</Row>
          </div>
        </aside>
      </div>
      <section className="panel pad halt-split">
        <div>
          <h2>WG minus W0 at the first halt</h2>
          <p>
            {!split.trigger
              ? 'Neither book halted.'
              : (split.first === 'tied' ? 'Both books' : split.first === 'left' ? 'WG' : 'W0') +
                ' triggered on ' +
                when(split.trigger) +
                '. ' +
                split.later_sessions +
                ' sessions followed.'}{' '}
            The split measures timing only.
          </p>
        </div>
        <Metric cls={tone(split.through_pp)} label="Through halt">
          {split.trigger ? delta(split.through_pp) : 'N/A'}
        </Metric>
        <Metric cls={tone(split.after_pp)} label="After halt">
          {split.trigger ? delta(split.after_pp) : 'N/A'}
        </Metric>
        <Metric label="Final lift" cls={tone(s.lift)}>
          {delta(s.lift)}
        </Metric>
      </section>
      {data.historical && (
        <section className="panel pad risk-costs">
          <div>
            <h2>{focus} · What remained after costs?</h2>
            <p>NAV units from 100 · Slippage and fees reduce price P&amp;L.</p>
          </div>
          <Metric label="Gross price P&L">
            {b.gross === null ? 'Unavailable' : signed(b.gross, 3)}
          </Metric>
          <Metric label="Fees">{signed(-b.fees || 0, 3)}</Metric>
          <Metric label="Slippage">{signed(-b.slippage || 0, 3)}</Metric>
          <Metric cls={tone(b.net_return)} label="Net P&L">
            {b.net_return === null ? 'Unavailable' : signed(b.end_nav! - 100, 3)}
          </Metric>
        </section>
      )}
    </>
  )
}

const methods = ['HAC 20', 'HAC 5', 'HAC 40', 'Block'] as const
export function Confidence({ data }: { data: ValidationData }) {
  const [method, select] = useState<(typeof methods)[number]>('HAC 20')
  const rows = minima.map((minimum) =>
    pairs.map((pair) => {
      const d = data.intervals.get(key({ ...reference, minimum }) + '/' + pair)
      const bounds =
        d && (method === 'Block' ? d.bootstrap : d.hac[method.slice(4) as '5' | '20' | '40'])
      return { pair, d, ci: bounds?.ci95_bp }
    }),
  )
  const limit = Math.max(
    0.01,
    ...rows.flatMap((r) => r.flatMap(({ ci, d }) => [...(ci ?? []), d?.mean_bp ?? 0])).map(Math.abs),
  )
  const primary = rows[0][0].ci
  const x = (value: number) => 50 + (value / limit) * 47 + '%'
  return (
    <>
      <section className="panel pad confidence">
        <div className="row">
          <h2>How uncertain is the daily difference?</h2>
          <Segments items={methods} value={method} set={select} label="Confidence interval method" />
        </div>
        <p>
          <strong>
            {!primary
              ? 'Primary interval unavailable.'
              : primary[0] <= 0 && primary[1] >= 0
                ? 'The strict WG−W0 interval includes zero.'
                : 'The strict WG−W0 interval excludes zero.'}
          </strong>{' '}
          Unadjusted daily differences in basis points use adjacent confirmed closes, including cash
          days. The vertical line marks zero. Missing marks make a comparison provisional.
        </p>
        <div className="ci-grid">
          {minima.map((m, i) => (
            <div key={m}>
              <h3>
                {policy(m)} · {m}/60
              </h3>
              <div className="ci-line">
                <small>Pair</small>
                <small>Usable</small>
                <small>Mean</small>
                <small>95% confidence interval</small>
              </div>
              {rows[i].map(({ pair, d, ci }) => (
                <div className="ci-line" key={pair}>
                  <strong>{pair.replace('-', '−')}</strong>
                  <span>{d ? d.usable + ' / ' + d.possible : '—'}</span>
                  <b>{d?.mean_bp != null ? signed(d.mean_bp, 3) : '—'}</b>
                  <div>
                    {ci && d?.mean_bp != null ? (
                      <>
                        <div className="ci-plot" aria-hidden="true">
                          <i style={{ left: x(ci[0]), right: 'calc(100% - ' + x(ci[1]) + ')' }} />
                          <b style={{ left: x(d.mean_bp) }} />
                        </div>
                        {signed(ci[0], 3)} to {signed(ci[1], 3)}
                      </>
                    ) : (
                      'Unavailable'
                    )}
                  </div>
                </div>
              ))}
            </div>
          ))}
        </div>
        <small>
          {method === 'Block'
            ? 'Paired 20-session blocks · 2,000 draws · At least 1,900 valid draws required.'
            : 'Bartlett HAC with ' + method.slice(4) + ' session lags · 20 lags is primary.'}{' '}
          At least 20 usable pairs required.
        </small>
      </section>
      <div className="sim-notes">
        <p>
          <strong>Descriptive only.</strong> There is no daily market control. Raw intervals cannot
          establish risk-adjusted superiority.
        </p>
        <p>
          <strong>Selection uncertainty is unavailable.</strong> Five-session basket means lack dated
          differences. Missing closes break adjacent pairs.
        </p>
      </div>
    </>
  )
}

export function Coverage({ data, current, change }: Views) {
  const a = data.audit
  const { execution } = current.setting
  return (
    <>
      {data.historical && (
        <section className="panel pad coverage-pair">
          <div>
            <h2>How does coverage change WG?</h2>
            <p>
              Compare the same clock and costs. 60/60 is primary. The 58/60 sensitivity allows two
              missing pairs.
            </p>
          </div>
          {minima.map((minimum) => {
            const b = data.scenario({ ...current.setting, minimum }).books.WG
            return (
              <button
                key={minimum}
                aria-pressed={current.setting.minimum === minimum}
                onClick={() => change({ minimum })}
              >
                <b>{minimum}/60</b>
                <span>
                  <small>Net</small>
                  <strong className={tone(b.net_return)}>{net(b.net_return)}</strong>
                </span>
                <span>
                  <small>Max DD</small>
                  <strong>{pct(b.max_drawdown)}</strong>
                </span>
                <span>
                  <small>Halt close</small>
                  <strong>{when(b.halt)}</strong>
                </span>
              </button>
            )
          })}
        </section>
      )}
      <div className="comparison-grid support-grid">
        <section className="panel pad">
          <h2>How often could the portfolios invest?</h2>
          <p>
            {a.scheduled} scheduled signals · {a.rejected_boundary} outside the boundary · {a.in_bounds}{' '}
            in bounds · At most {a.max_opening_opportunities} openings
          </p>
          <div className="tablewrap" tabIndex={0}>
            <table aria-label="Coverage and admission">
              <thead>
                <tr>
                  <th>Signal coverage</th>
                  <th>60/60</th>
                  <th>58/60</th>
                </tr>
              </thead>
              <tbody>
                {(
                  [
                    ['Eligible in bounds', (c) => c.in_bounds],
                    ['Missing market input', (c) => c.gates.MISSING_CURRENT_MARKET],
                    ['Short gate history', (c) => c.gates.INSUFFICIENT_HISTORY],
                    ['Intentional veto', (c) => c.gates.DISCRETIONARY_BLOCK],
                    ['Admitted', (c) => c.gates.ADMIT],
                    ['Complete selections · ' + execution, (c) => c.matched[execution].complete],
                    ['Changed sets before gate', (c) => c.changed_sets],
                    ['Reorders only', (c) => c.reordered_only],
                    ['New WG slots vs W0', (c) => c.added + ' / ' + c.wg_slots],
                  ] as [string, (c: (typeof a.coverage)['60']) => number | string][]
                ).map(([label, read]) => (
                  <tr key={label}>
                    <th>{label}</th>
                    {minima.map((m) => (
                      <td key={m}>{read(a.coverage[m])}</td>
                    ))}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          <small>
            Admitted dates include opportunities after halts. Missing market evidence blocks new risk for
            every book.
          </small>
        </section>
        <section className="panel pad">
          <div className="row">
            <h2>How much capital was exposed?</h2>
            <Segments
              items={minima}
              value={current.setting.minimum}
              label="Exposure coverage"
              set={(minimum) => change({ minimum })}
              render={(m) => m + '/60'}
            />
          </div>
          <p>
            Mean confirmed closing exposure · {execution} IST · {current.setting.fee_bp} bp fee +{' '}
            {current.setting.slippage_bp} bp slip per side
          </p>
          <div className="tablewrap" tabIndex={0}>
            <table aria-label="Exposure and participation">
              <thead>
                <tr>
                  <th>Book</th>
                  <th>Mean exposure</th>
                  <th>Invested cohorts</th>
                  <th>Stale</th>
                </tr>
              </thead>
              <tbody>
                {displayOrder(data).map((arm) => {
                  const b = current.books[arm]
                  return (
                    <tr key={arm}>
                      <th>
                        <Arm arm={arm} />
                      </th>
                      <td>
                        <div className="exposure-read">
                          <span>
                            {b.mean_exposure !== null && (
                              <i style={{ background: inks[arm], width: 100 * b.mean_exposure + '%' }} />
                            )}
                          </span>
                          {pct(b.mean_exposure)}
                        </div>
                      </td>
                      <td>{b.invested_cohorts}</td>
                      <td>{b.stale_days}</td>
                    </tr>
                  )
                })}
              </tbody>
            </table>
          </div>
          <Row label="Sessions">{data.sessions}</Row>
          <Row label="Sessions with no records">{a.calendar_counts.target_unobserved_count}</Row>
          <p>
            M can bypass a veto or short gate history. MG applies the gate to the same momentum rule.
            Different participation can change results.
          </p>
        </section>
      </div>
    </>
  )
}
