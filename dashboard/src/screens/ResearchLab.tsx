import { useState } from 'react'
import { LockKeyhole } from 'lucide-react'
import { lab } from '../engine/load'
import { armKeys, type Arm, type Fee } from '../engine/keys'
import { dateLabel, inr, num, pct, signed, tone } from '../math/format'
import { Chart } from '../ui/Chart'
import { colors, Fees, Legend, Metric, Row, Segments } from '../ui/base'

const names: Record<Arm, string> = {
  M: 'Momentum',
  MG: 'Gated momentum',
  B: 'F1 only',
  F: 'Full strategy',
  R: 'Simple gate',
  U: 'Ungated',
  O1: 'Omit F1 + screen',
  O2: 'Omit F2',
  O3: 'Omit F3',
  O4: 'Omit F4',
  O5: 'Omit F5',
}
const views = ['Portfolios', 'Omissions', 'Coverage', 'Evidence'] as const
export function ResearchLab({ fee, set }: { fee: Fee; set: (v: Fee) => void }) {
  const [tab, switchTo] = useState<(typeof views)[number]>('Portfolios')
  const [ref, select] = useState<Arm>('B')
  const [cursor, move] = useState(30)
  const r = lab[fee],
    full = r.arms.F,
    s = full.summary
  const comparison = r.contrasts['F-' + ref]
  const grid = {
    cursor,
    onCursor: move,
    xLabel: (i: number) => dateLabel(full.days[i].date),
    ticks: [0, 5, 10, 15, 20, 25, 30],
  }
  const traces = (key: 'confirmed_nav' | 'drawdown') =>
    (['F', ref] as const).map((k) => ({
      name: k,
      color: k === 'F' ? colors.f : colors.m,
      values: r.arms[k].days.map((d) => (d[key] === null ? null : Number(d[key]))),
    }))
  const missing = tab === 'Evidence'
  return (
    <>
      <div className="row options">
        <Segments label="Research section" items={views} value={tab} set={switchTo} />
        <span className="clock">
          <LockKeyhole /> Independent lab fee
          <Fees fee={fee} set={set} />
        </span>
      </div>
      {missing ? (
        <div className="layout">
          <section className="panel pad stack">
            <div className="development">
              <span className="eyebrow">Provisional historical inputs · Fortitude-R3A.md</span>
              <h2>Development coverage</h2>
              <p>
                Scheduled signals with at least 60 names meeting all four stock inputs, then each
                additional market requirement.
              </p>
              <div className="tablewrap">
                <table>
                  <thead>
                    <tr>
                      <th scope="col">Cumulative requirement</th>
                      <th scope="col">60/60 reference</th>
                      <th scope="col">58/60 sensitivity</th>
                    </tr>
                  </thead>
                  <tbody>
                    {[
                      ['Four stock inputs', 117, 263],
                      ['+ Current market vector', 115, 139],
                      ['+ Simple gate history', 100, 121],
                    ].map(([label, ...counts]) => (
                      <tr key={label}>
                        <th scope="row">{label}</th>
                        {counts.map((n, j) => (
                          <td key={j}>
                            {n} / 267
                            <div className="track">
                              <i style={{ width: (Number(n) / 267) * 100 + '%' }} />
                            </div>
                          </td>
                        ))}
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
              <small>
                Input availability only. These counts measure neither trades nor returns and contain no
                model predictions.
              </small>
            </div>
            <h2>Historical strategy performance · Pending</h2>
            <p>
              The examples test portfolio accounting. They cannot establish alpha, statistical
              significance or predictive accuracy.
            </p>
            <div>
              {[
                'Net lift over gated F1',
                'Adjusted alpha · 95% interval',
                'Rank IC and conditional slopes',
                '20-session block bootstrap',
                'Holm-adjusted omission tests',
                'Persistent noise controls',
              ].map((label) => (
                <Row key={label} label={label}>
                  Pending
                </Row>
              ))}
            </div>
            <h3>What would count as evidence?</h3>
            <p>
              P03 proposes a positive daily net lift and a positive lower 95% bound for the adjusted
              intercept. Compare the full strategy against gated F1 first, then ordinary momentum.
              Preserve matched session spacing and report exposure, costs and losses.
            </p>
            <p>
              C3A and R3A are separately tested synthetic modules. Neither generated the C2C case
              tickets. Historical imports remain disabled.
            </p>
          </section>
          <aside className="panel pad stack">
            <h2>Model extensions</h2>
            {[
              [
                'HMM · Regime',
                'Filtered probability of next-session stress. Current gates are preset booleans.',
              ],
              [
                'ICIR · Rank weights',
                'Rolling information coefficient consistency using mature labels. Core weights stay equal.',
              ],
              [
                'HAR-RV · Sizing',
                'Held-period variance including overnight risk. Core sizing uses ATR.',
              ],
            ].map(([k, v]) => (
              <div key={k} className="callout">
                <h3>{k}</h3>
                <p>{v}</p>
                <small>Estimates unavailable</small>
              </div>
            ))}
          </aside>
        </div>
      ) : tab === 'Coverage' ? (
        <div className="layout">
          <section className="panel pad stack">
            <h2>Joint eligibility · Synthetic input mask</h2>
            <p>
              Names with all required inputs out of prior members. At least 60 are needed for new risk. A
              market veto can still block a full mask.
            </p>
            <div className="coverage">
              {r.panels.map((p) => (
                <div key={p.date}>
                  <b>{dateLabel(p.date)}</b>
                  <div className="track">
                    <i style={{ width: p.prior ? (p.eligible / p.prior) * 100 + '%' : '0%' }} />
                  </div>
                  <span>
                    {p.eligible} / {p.prior}
                  </span>
                  <span className={p.reason || !p.f5 ? 'amber' : ''}>
                    {p.reason ? 'Boundary' : p.f5 ? 'Open' : 'F5 veto'}
                  </span>
                </div>
              ))}
            </div>
            <small>The last signal cannot finish a five-session holding period within the block.</small>
          </section>
          <aside className="panel pad stack">
            <h2>Gross label coverage</h2>
            <Row label="Non-cash choices">{r.coverage.planned_non_cash}</Row>
            <Row label="Measured">{r.coverage.measured}</Row>
            <Row label="Jointly complete">{r.coverage.joint_complete}</Row>
            <Row label="Stale closes · F">{s.stale_dates.length}</Row>
            <p>
              See Evidence for provisional development coverage. The same 60 or more names must each have
              12 valid shocks and eight completed recoveries in 126 regular sessions. Other input and
              gate checks still apply.
            </p>
          </aside>
        </div>
      ) : (
        <>
          <div className="layout">
            <section className="panel labchart">
              <div className="row charthead">
                <h2>Closing equity · INR</h2>
                <Legend
                  items={[
                    ['F · Full', colors.f],
                    [ref + ' · ' + names[ref], colors.m],
                  ]}
                />
              </div>
              <Chart
                {...grid}
                label="Equity"
                lines={traces('confirmed_nav')}
                height={178}
                yLabel={(v) => num(v / 1000, 0).replace(',', '') + 'k'}
                format={(v) => inr(v, 0)}
              />
              <div className="row charthead">
                <h3>Drawdown from peak</h3>
                <small>
                  {grid.xLabel(cursor)} · F {pct(full.days[cursor].drawdown)}
                </small>
              </div>
              <Chart
                {...grid}
                label="Drawdown"
                lines={traces('drawdown')}
                height={134}
                domain={[
                  Math.min(-0.001, ...traces('drawdown').flatMap((l) => l.values.map((v) => v ?? 0))) *
                    1.05,
                  0,
                ]}
                yLabel={(v) => pct(v, 1)}
                format={(v) => pct(v)}
              />
            </section>
            <aside className="panel pad stack">
              <div className="row">
                <h2>Matched pair</h2>
                <select
                  aria-label="Compare full strategy against"
                  value={ref}
                  onChange={(e) => select(e.target.value as Arm)}
                >
                  {armKeys
                    .filter((k) => k !== 'F')
                    .map((k) => (
                      <option key={k} value={k}>
                        {k} · {names[k]}
                      </option>
                    ))}
                </select>
              </div>
              <div className="row">
                <Metric label="F · Net P&L" cls={tone(s.net_pnl)}>
                  {inr(s.net_pnl, 2, true)}
                </Metric>
                <Metric label={'F − ' + ref + ' · daily mean'}>
                  {comparison?.mean_net_bp != null
                    ? signed(comparison.mean_net_bp) + ' bp'
                    : 'Unavailable'}
                </Metric>
              </div>
              <div>
                <Row label="Paired sessions">{comparison?.paired_days ?? 'Unavailable'}</Row>
                <Row label="F · Worst drawdown" cls="loss">
                  {pct(s.worst_confirmed_drawdown)}
                </Row>
                <Row label="F · Fees">{inr(s.charges)}</Row>
                <Row label="F · Mean exposure">{pct(s.mean_confirmed_exposure)}</Row>
                <Row label="F · Risk breaches">{s.risk_breaches}</Row>
              </div>
              <p>
                Matched daily arithmetic returns after costs. Fee stress uses a separate Python run with
                its own orders and sizes.
              </p>
            </aside>
          </div>
          <section className="panel pad stack">
            <div className="row">
              <h2>{tab === 'Omissions' ? 'Factor omissions' : 'Portfolio comparison'}</h2>
              <small>Select a book to change the chart</small>
            </div>
            <div className="tablewrap">
              <table>
                <thead>
                  <tr>
                    {[
                      'Strategy',
                      'Net return',
                      'Worst DD',
                      'Exposure',
                      'Turnover · INR',
                      'Buys / sells',
                      '20 bp · net ₹',
                      '40 bp · net ₹',
                    ].map((h) => (
                      <th key={h}>{h}</th>
                    ))}
                  </tr>
                </thead>
                <tbody>
                  {armKeys
                    .filter((k) => k === 'F' || k.startsWith('O') === (tab === 'Omissions'))
                    .map((k) => {
                      const book = r.arms[k].summary
                      return (
                        <tr key={k} className={k === ref ? 'selected' : ''}>
                          <td>
                            {k === 'F' ? (
                              <b className="gain">F · Full strategy</b>
                            ) : (
                              <button className="link" onClick={() => select(k)}>
                                {k} · {names[k]}
                              </button>
                            )}
                          </td>
                          <td className={tone(book.net_return)}>{pct(book.net_return, 3, true)}</td>
                          <td>{pct(book.worst_confirmed_drawdown)}</td>
                          <td>{pct(book.mean_confirmed_exposure)}</td>
                          <td>{inr(book.turnover_inr, 0)}</td>
                          <td>
                            {book.event_counts.BUY ?? 0} / {book.event_counts.SELL ?? 0}
                          </td>
                          {([20, 40] as const).map((cost) => (
                            <td key={cost}>{inr(lab[cost].arms[k].summary.net_pnl, 2, true)}</td>
                          ))}
                        </tr>
                      )
                    })}
                </tbody>
              </table>
            </div>
            {tab === 'Omissions' && (
              <p>
                O1 removes the F1 screen and ranking weight. O2–O4 retain the shortlist. O5 removes the
                gate and matches the ungated strategy.
              </p>
            )}
          </section>
          <section className="panel pad stack">
            <div className="row">
              <h2>Monthly returns · Full strategy</h2>
              <small>
                1% target reached in {s.target_hits} / {s.evaluated_months} full confirmed months
              </small>
            </div>
            {full.months.map((m) => (
              <Row
                key={m.month}
                label={m.month + ' · ' + m.sessions + ' sessions'}
                cls={tone(m.net_return)}
              >
                {pct(m.net_return, 3, true)} · {inr(m.pnl, 2, true)} ·{' '}
                {m.target_met === null
                  ? m.full
                    ? 'Unconfirmed'
                    : 'Partial · excluded'
                  : m.target_met
                    ? 'Target met'
                    : 'Below target'}
              </Row>
            ))}
          </section>
        </>
      )}
    </>
  )
}
