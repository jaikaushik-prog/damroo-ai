import { useState } from 'react'
import {
  ArrowRight,
  ArrowUpRight,
  Check,
  CircleHelp,
  LockKeyhole,
  ReceiptText,
  Wallet,
} from 'lucide-react'
import { budget, rationale, type Pick } from '../math/decision'
import { Memo } from '../ui/Memo'
import { paths, type Result } from '../engine/load'
import type { Decision } from '../engine/views'
import { examples, illustration, syntheticDay, type Example } from '../math/paths'
import { dateLabel, inr, num, pct, session, signed, tone } from '../math/format'
import { Chart, Spark } from '../ui/Chart'
import { colors, Legend, Metric, Row, Segments } from '../ui/base'

type Props = {
  blindTour: boolean
  data: Decision
  pick: Pick | null
  choose: (pick: Pick | null) => void
  result: Result | null
  compare: () => void
  reveal: () => void
  hide: () => void
  next: () => void
  review: () => void
  gate: () => void
  inspect: (v: Example) => void
}
const sketch = illustration(paths)
const lines = [
  { name: 'Stock A', values: sketch.A, color: colors.a },
  { name: 'Stock B', values: sketch.B, color: colors.b },
]
function PriceChart() {
  const [i, move] = useState(60)
  return (
    <section className="panel price">
      <div className="row charthead">
        <div>
          <h2>Price paths</h2>
          <small>Illustrative daily closes · Indexed to 100</small>
        </div>
        <Legend
          items={[
            ['Stock A', colors.a],
            ['Stock B', colors.b],
          ]}
        />
      </div>
      <Chart
        lines={lines}
        domain={[98, 114]}
        ticks={[0, 10, 20, 30, 40, 50, 60]}
        label="Price and relative performance"
        cursor={i}
        onCursor={move}
        xLabel={session}
        histogram
        bands={[{ start: 27, end: 28, label: 'A jumps in one session', color: colors.a }]}
      />
      <div className="readout row">
        <span>{i === 60 ? 'Signal close' : session(i)}</span>
        <b className="blue">A &nbsp;{num(sketch.A[i])}</b>
        <b className="amber">B &nbsp;{num(sketch.B[i])}</b>
        <span>A−B &nbsp;{signed(sketch.A[i] - sketch.B[i])} pts</span>
      </div>
    </section>
  )
}

function Ticket({ data: d, pick, result, choose, compare, reveal, hide, next, review }: Props) {
  const { order: o } = d
  const ticket = result?.ticket
  const decision = pick ? rationale(d) : null
  if (result)
    return (
      <div className="ticket stage">
        <div className="row">
          <span className="eyebrow">{result.title}</span>
          <button className="link" onClick={hide}>
            Hide execution
          </button>
        </div>
        {ticket ? (
          <>
            <div>
              <h2 className={'big ' + tone(ticket.net)}>{inr(ticket.net / 100, 2, true)}</h2>
              <p>
                Stock B net · {ticket.buy.quantity} shares · {d.fee} bp per side
              </p>
            </div>
            <div>
              <Row label={'BUY · ' + dateLabel(ticket.buy.instant.slice(0, 10))}>
                {inr(ticket.buy.price)}
              </Row>
              <Row
                label={
                  'SELL · ' +
                  dateLabel(ticket.sell.instant.slice(0, 10)) +
                  ' · ' +
                  (ticket.sell.reason === 'STOP_OPEN' ? 'gap' : 'scheduled')
                }
              >
                {inr(ticket.sell.price)}
              </Row>
              <Row label="Gross P&L">{inr(ticket.gross / 100, 2, true)}</Row>
              <Row label="Buy + sell fees">
                {inr(ticket.buy.charge)} + {inr(ticket.sell.charge)}
              </Row>
              <Row label="Full book net P&L" cls={tone(result.summary.F.net_pnl)}>
                {inr(result.summary.F.net_pnl, 2, true)}
              </Row>
            </div>
            <p>
              {Number(ticket.overshoot) > 0
                ? `The first executable price was ${inr(ticket.overshoot)} below the ${inr(ticket.stop)} stop.`
                : `The ${inr(ticket.stop)} stop held. The nine other positions closed flat before fees.`}
            </p>
          </>
        ) : (
          <>
            <h2 className="amber">STAY OUT · Hold cash</h2>
            <p>F5 blocked new exposure before any ticket was created. Stock B still ranked tenth.</p>
            <div>
              <Row label="Strategy">{d.reasons.F}</Row>
              <Row label="Simple gate">{d.reasons.R}</Row>
              <Row label="Portfolio fees">{inr(result.summary.F.charges)}</Row>
              <Row label="Ungated book · net">{inr(result.summary.U.net_pnl, 2, true)}</Row>
            </div>
            <p>Market inputs are preset. A fitted stress probability is unavailable.</p>
          </>
        )}
        <div className="row">
          <button className="secondary" onClick={next}>
            Next case
          </button>
          <button className="primary" onClick={review}>
            View attribution <ArrowRight />
          </button>
        </div>
      </div>
    )
  if (pick && decision)
    return (
      <div className={'ticket stage decision-ticket ' + (o ? 'admitted' : 'blocked')}>
        <div className="row">
          <span className="eyebrow">Your pick · {pick === 'Cash' ? pick : 'Stock ' + pick}</span>
          <button className="link" onClick={() => choose(null)}>
            Try again
          </button>
        </div>
        <div className="order-action">
          <h2 className={'big ' + (o ? 'gain' : 'amber')}>
            {o ? 'BUY · Stock ' + decision.selected : 'STAY OUT'}
          </h2>
          <span>{o ? 'Limit order' : 'Keep cash'}</span>
        </div>
        <p>
          {o ? (
            <>
              <strong>{decision.support.label.split(' · ')[1]}</strong> gives {decision.selected} its
              largest advantage. The market gate is open for {dateLabel(d.entry)} at 09:15 IST only.
            </>
          ) : (
            <>
              {decision.selected} leads by {num(decision.delta)} points. The market gate vetoes all new
              entries for this rebalance.
            </>
          )}
        </p>
        <div>
          {o ? (
            <>
              <div className="order-terms">
                <Metric label="Frozen order">{o.quantity} shares</Metric>
                <Metric label="Entry limit">≤ {inr(o.limit)}</Metric>
                <Metric label="Risk · 0.5%">{inr(budget(d), 0)}</Metric>
              </div>
              <Row label="Stop · 2 × ATR">{inr(o.distance)} below fill</Row>
              <Row label="Cancel entry">No print or above limit</Row>
            </>
          ) : (
            <>
              <Row label="F5 gate">{d.reasons.F}</Row>
              <Row label="New orders">0</Row>
              <Row label="Entry limit / stop">No ticket</Row>
              <Row label="Risk budget · unused">{inr(budget(d), 0)}</Row>
            </>
          )}
        </div>
        <div className="stack tight">
          <button className="secondary" onClick={compare}>
            Challenge the ranking <ArrowRight />
          </button>
          <button className="primary" onClick={reveal}>
            <ReceiptText />
            {o ? 'Reveal execution' : 'Reveal gate impact'}
          </button>
        </div>
      </div>
    )
  return (
    <div className="ticket blind stage">
      <div className="row">
        <span className="eyebrow">Investment committee</span>
        <span className="mono">
          Slot {d.selections.F.length} / {d.selections.F.length}
        </span>
      </div>
      <div>
        <h2>Cast your vote</h2>
        <p>Nine names are agreed. Allocate the last slot for the next five sessions.</p>
      </div>
      <div>
        <div className="slots">
          {d.selections.F.filter((id) => d.selections.B.includes(id)).map((id) => (
            <span key={id} title={id}>
              <Check />
            </span>
          ))}
          <span>?</span>
        </div>
        <div className="row mono">
          <span>9 shared names</span>
          <span>1 open slot</span>
        </div>
      </div>
      <div className="votes">
        {(['A', 'B'] as const).map((k) => (
          <button className={'stock ' + k} key={k} onClick={() => choose(k)}>
            <i aria-hidden />
            {'Stock ' + k}
          </button>
        ))}
        <button className="secondary" onClick={() => choose('Cash')}>
          <Wallet /> Keep the slot in cash
        </button>
      </div>
      <div className="hint">
        <LockKeyhole /> Your pick reveals the strategy’s choice. The exit stays hidden.
      </div>
    </div>
  )
}
const tileNames = [
  ['Durability', 'Strongest 30 min'],
  ['Defence', 'Market shock'],
  ['Recovery', 'Round trip'],
]
function Shortcuts({ inspect }: PickProps) {
  return (
    <div className="shortcuts">
      {examples.map((v, i) => {
        const day = syntheticDay('Complete', v)
        const [a, b] = [
          [6, 25],
          [24, 41],
          [23, 62],
        ][i]
        const lines = [
          { name: 'Market', values: day.M.slice(a, b), color: colors.m },
          { name: 'A', values: day.A.slice(a, b), color: colors.a },
          { name: 'B', values: day.B.slice(a, b), color: colors.b },
        ]
        return (
          <button className="panel tile" key={v} onClick={() => inspect(v)}>
            <div>
              <span className="mono">
                F{i + 2} / {tileNames[i][0]}
              </span>
              <h3>{tileNames[i][1]}</h3>
            </div>
            <Spark lines={lines} />
            <ArrowUpRight />
          </button>
        )
      })}
    </div>
  )
}
type PickProps = { inspect: Props['inspect'] }

function Portfolio({ result, data: d }: { result: Result | null; data: Decision }) {
  const [index, select] = useState(0)
  const day = result?.days[index]
  const t = result?.ticket
  const intent = day?.actions.find((a) => a.id === 'B')
  return (
    <>
      <div className={'panel account ' + (result ? '' : 'mandate')} aria-label="Portfolio Desk mandate">
        <Metric label="Portfolio NAV">{inr(day ? day.confirmed_nav : d.initial, day ? 2 : 0)}</Metric>
        <Metric label="Cash">{inr(day ? day.cash : d.initial, day ? 2 : 0)}</Metric>
        <Metric label="Exposure">{pct(day ? day.exposure : 0)}</Metric>
        <Metric label="Drawdown" cls={day?.drawdown ? 'loss' : ''}>
          {pct(day ? day.drawdown : 0)}
        </Metric>
        {result ? (
          <Segments
            label="Portfolio session"
            items={result.days.map((_, i) => i)}
            value={index}
            set={select}
            render={(v) => 'D' + (v + 1)}
          />
        ) : (
          <>
            <Metric label="Risk per name">{inr(budget(d), 0)} · 0.5%</Metric>
            <Metric label="Capital cap">10%</Metric>
            <Metric label="Rebalance">5 sessions</Metric>
            <Metric label="Halt at close">8% DD</Metric>
          </>
        )}
      </div>
      {result && day && (
        <section className="panel pad stack">
          <div className="row">
            <h2>Portfolio ledger</h2>
            <small>{dateLabel(day.date, true)} · 15:30 IST</small>
          </div>
          <p>
            {!d.gate
              ? 'STAY OUT · New exposure blocked at the signal.'
              : intent?.action === 'HOLD'
                ? 'HOLD · Stock B remains in the book. No exit was due at this close.'
                : intent?.action === 'SELL'
                  ? 'SELL · Stock B is scheduled to exit at the next tradable open.'
                  : 'Stock B is no longer held at this close.'}{' '}
            {Object.keys(day.holdings).length} positions held.
          </p>
          {t && (
            <div className="tablewrap">
              <table>
                <caption>
                  Stock B fills · Cash after each fill includes all earlier portfolio activity
                </caption>
                <thead>
                  <tr>
                    {['Execution · IST', 'Action', 'Reason', 'Shares', 'Price', 'Fee', 'Cash after'].map(
                      (x) => (
                        <th key={x}>{x}</th>
                      ),
                    )}
                  </tr>
                </thead>
                <tbody>
                  {[t.buy, t.sell].map((e) => (
                    <tr key={e.action}>
                      <td>
                        {dateLabel(e.instant.slice(0, 10))} · {e.instant.slice(11, 16)}
                      </td>
                      <td>{e.action}</td>
                      <td>{e.reason}</td>
                      <td>{e.quantity}</td>
                      <td>{inr(e.price)}</td>
                      <td>{inr(e.charge)}</td>
                      <td>{inr(e.cash)}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
          <p>
            Whole book · {inr(result.summary.F.charges)} total charges ·{' '}
            {inr(result.summary.F.ending_cash)} ending cash · {result.summary.F.risk_breaches} risk{' '}
            {result.summary.F.risk_breaches === 1 ? 'breach' : 'breaches'}
          </p>
        </section>
      )}
    </>
  )
}

export function Terminal(props: Props) {
  const { data: d, pick, result, inspect, compare } = props
  return (
    <>
      <div className="hero row">
        <div>
          <h1>
            Which <em>{pct(d.momentum, 0)}</em> winner gets the last slot?
          </h1>
          <p>
            {!pick
              ? 'Both gained the same amount over 60 sessions. One relied more on a single jump.'
              : result
                ? result.ticket
                  ? 'The sale is complete. Compare the ticket with the whole book.'
                  : 'The portfolio stayed in cash. The ungated book shows the alternative.'
                : d.gate
                  ? 'The ticket fixes size, price and risk before execution.'
                  : 'The market gate keeps the portfolio in cash despite a clear ranking.'}
          </p>
        </div>
        <div className="funnel">
          <Metric label="Eligible">{d.breadth}</Metric>
          <Metric label="Shortlist">{d.ranking.length}</Metric>
          <Metric label="Position limit">{d.selections.F.length}</Metric>
          {props.blindTour ? (
            <Metric label="Entry gate">Sealed</Metric>
          ) : (
            <button onClick={props.gate}>
              <Metric label="F5 · Admission" cls={d.gate ? 'gain' : 'amber'}>
                {d.gate ? 'Open' : 'Blocked'} <CircleHelp />
              </Metric>
            </button>
          )}
        </div>
      </div>
      <div className="layout home">
        <PriceChart />
        <aside className="panel" aria-live="polite">
          <Ticket key={result ? 'filled' : (pick ?? 'blind')} {...props} />
        </aside>
      </div>
      {!props.blindTour && <Shortcuts inspect={inspect} />}
      <Portfolio key={result ? 'open' : 'signal'} result={result} data={d} />
      {pick && (
        <section className="panel pad stack">
          <h2>Investment Decision Memo</h2>
          <Memo data={d} pick={pick} />
        </section>
      )}
      {pick && (
        <details className="panel ranks">
          <summary>Ranked decisions · {d.ranking.length} candidates</summary>
          <div className="tablewrap">
            <table>
              <thead>
                <tr>
                  {['Rank', 'Name', 'Score', 'Decision', 'Reason'].map((v) => (
                    <th key={v}>{v}</th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {d.ranking.map((r, i) => {
                  const action = d.actions.find((a) => a.id === r.id)
                  return (
                    <tr key={r.id}>
                      <td>{i + 1}</td>
                      <td>{r.id}</td>
                      <td>{num(100 * r.score)}</td>
                      <td>{action?.action ?? 'STAY OUT'}</td>
                      <td>{action?.reason ?? (i >= 10 ? 'Outside ten slots' : 'F5 blocked')}</td>
                    </tr>
                  )
                })}
              </tbody>
            </table>
          </div>
          <button className="link" onClick={compare}>
            Compare ranking methods <ArrowRight />
          </button>
        </details>
      )}
    </>
  )
}
