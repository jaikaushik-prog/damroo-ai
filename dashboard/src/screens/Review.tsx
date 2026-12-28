import { Validation } from '../evidence/ValidationReview'
import { Simulation, type SimulationNavigation } from '../evidence/Simulation'
import { HistoricalEvidence } from '../evidence/HistoricalEvidence'
import { ArrowLeft, LockKeyhole, ReceiptText } from 'lucide-react'
import type { Result } from '../engine/load'
import type { Fee } from '../engine/keys'
import type { Decision } from '../engine/views'
import { inr, pct, tone } from '../math/format'
import { stock, type Pick } from '../math/decision'
import { Head, Metric, Row, Segments } from '../ui/base'
import { Memo } from '../ui/Memo'
import { ResearchLab } from './ResearchLab'

const views = ['Decision Attribution', 'Historical Evidence', 'Synthetic Research Lab'] as const
export type ReviewView =
  (typeof views)[number] | 'Portfolio Simulation' | 'Validation' | 'Synthetic preview'
const names = { M: 'Conventional momentum', B: 'F1 only', F: 'Full strategy', U: 'Ungated strategy' }
const money = (paise: number) => inr(paise / 100, 2, true)
type Props = {
  simulationTabs: SimulationNavigation
  section: ReviewView
  change: (view: ReviewView) => void
  data: Decision
  pick: Pick | null
  result: Result | null
  reveal: () => void
  hide: () => void
  back: () => void
  labFee: Fee
  labFees: (fee: Fee) => void
}

export function Matched({ result: r }: { result: Result }) {
  return (
    <div className="tablewrap matched">
      <table>
        <caption>Matched portfolios · {r.fee} bp per side</caption>
        <thead>
          <tr>
            <th scope="col">Portfolio</th>
            <th scope="col">Net P&amp;L</th>
            <th scope="col">Full minus book</th>
            <th scope="col">Fees</th>
            <th scope="col">Mean exposure</th>
          </tr>
        </thead>
        <tbody>
          {r.attribution.matched.map(({ key, total, increment }) => {
            const book = r.summary[key]
            return (
              <tr key={key} className={key === 'F' ? 'selected' : ''}>
                <th scope="row">
                  {names[key]} · Arm {key}
                </th>
                <td className={tone(total)}>{money(total)}</td>
                <td className={tone(increment)}>{key === 'F' ? 'Base' : money(increment)}</td>
                <td>{inr(book.charges)}</td>
                <td>{pct(book.mean_confirmed_exposure)}</td>
              </tr>
            )
          })}
        </tbody>
      </table>
    </div>
  )
}

function Waterfall({ result: r }: { result: Result }) {
  const { full, peers, count, matched } = r.attribution
  const executed = r.ticket
  const ungated = matched.find((m) => m.key === 'U')!.total
  const difference = ungated - full
  const steps = executed
    ? ([
        ['Stock B ticket', 0, executed.net],
        ['Other ' + count + ' positions', executed.net, full],
        ['Full portfolio', 0, full],
      ] as const)
    : ([
        ['Ungated portfolio', 0, ungated],
        [difference > 0 ? 'Foregone gain' : 'Avoided loss', ungated, full],
        ['Full portfolio', 0, full],
      ] as const)
  const stops = steps.flatMap(([, from, to]) => [from, to])
  const low = Math.min(...stops),
    high = Math.max(...stops)
  const y = (v: number) => 7 + (86 * (v - low)) / (high - low || 1) + '%'
  return (
    <section className="panel pad stack bridge">
      <div className="row">
        <h2>{executed ? 'Ticket to portfolio' : 'Impact of the market gate'}</h2>
        <small>Net of fees · INR</small>
      </div>
      <figure
        className="waterfall"
        aria-label={executed ? 'Realised contributions' : 'Ungated and gated comparison'}
      >
        <div className="axis" aria-hidden>
          <span className="zero" style={{ bottom: y(0) }}>
            ₹0
          </span>
        </div>
        {steps.map(([name, from, to], i) => (
          <div key={name} className="column">
            <div className="indexbar" aria-hidden>
              <span
                className={
                  'block ' +
                  (i === 2 ? 'total ' : '') +
                  (!executed && i === 1 ? 'amber' : tone(to - from))
                }
                style={{
                  bottom: y(Math.min(from, to)),
                  height: (86 * Math.abs(to - from)) / (high - low || 1) + '%',
                }}
              />
              {i < 2 && <i className="connector" style={{ bottom: y(to) }} />}
            </div>
            <span>{name}</span>
            <b className={!executed && i === 1 ? 'amber' : tone(to - from)}>{money(to - from)}</b>
          </div>
        ))}
      </figure>
      <p>
        {executed ? (
          <>
            Stock B contributed {money(executed.net)}. The other {count} positions contributed{' '}
            {money(peers)} after fees. Together they delivered{' '}
            <strong className={tone(full)}>{money(full)}</strong>.
          </>
        ) : (
          <>
            F5 kept the portfolio in cash.{' '}
            {difference > 0
              ? 'Foregone net gain'
              : difference < 0
                ? 'Loss avoided'
                : 'No net difference'}{' '}
            · <strong className="amber">{inr(Math.abs(difference) / 100)}</strong> relative to the
            ungated book. No trade or loss was booked.
          </>
        )}
      </p>
    </section>
  )
}

export function ExecutionFacts({ result: r, pick }: { result: Result; pick: Pick }) {
  const t = r.ticket
  const alternative = r.attribution.f1Ticket
  return (
    <div className="facts">
      {t ? (
        <>
          <Row label="Stock B · quantity × entry">
            {t.buy.quantity} × {inr(t.buy.price)}
          </Row>
          <Row
            label={
              t.sell.reason === 'STOP_OPEN' ? 'SELL · Stop / execution' : 'SELL · Stop / scheduled exit'
            }
          >
            {inr(t.stop)} / {inr(t.sell.price)}
          </Row>
          <Row label="Gross P&L / fees">
            {money(t.gross)} / {inr(t.costs / 100)}
          </Row>
          <Row label="Ticket net" cls={tone(t.net)}>
            {money(t.net)}
          </Row>
        </>
      ) : (
        <Row label="Stock B · F5 veto">No ticket</Row>
      )}
      <div className="reconciled">
        <Row label="Other positions · net">{t ? money(r.attribution.peers) : 'None'}</Row>
        <Row label="Full book · net" cls={tone(r.attribution.full)}>
          {money(r.attribution.full)}
        </Row>
      </div>
      <small>
        Your vote · {stock(pick)}.{' '}
        {pick === 'A' && alternative !== null
          ? 'Stock A net · ' + money(alternative) + ' in the F1-only book.'
          : pick === 'Cash'
            ? 'You left the last slot open.'
            : t
              ? 'Your pick matches the strategy.'
              : 'The gate overruled the selection.'}{' '}
        Your vote never changes a fill.
      </small>
    </div>
  )
}

function Attribution({ result: r, pick, hide }: { result: Result; pick: Pick; hide: () => void }) {
  const c = r.choice
  const lift = r.attribution.matched.find((x) => x.key === 'B')!.increment
  return (
    <div className="stack stage attribution">
      <div className="layout review-grid">
        <Waterfall result={r} />
        <section className="panel pad stack">
          <div className="row">
            <span className="eyebrow">
              Case {r.id} · {r.title}
            </span>
            <button className="link" onClick={hide}>
              <LockKeyhole /> Hide execution
            </button>
          </div>
          <div className="row">
            <Metric label="Full portfolio · net" cls={tone(r.attribution.full)}>
              {money(r.attribution.full)}
            </Metric>
            <Metric label="Full minus F1 only" cls={tone(lift)}>
              {money(lift)}
            </Metric>
          </div>
          <ExecutionFacts result={r} pick={pick} />
        </section>
      </div>
      <div className="layout review-grid">
        <section className="panel pad">
          <Matched result={r} />
          <small>Each book uses its own orders. Exposure averages confirmed closing observations.</small>
        </section>
        <section className="panel pad stack tight">
          <h2>Gross selection effect</h2>
          <small>Hypothetical · Five-session open to open</small>
          <div>
            <Row label="A displaced / B inserted">
              {pct(c.labels.A, 2, true)} / {pct(c.labels.B, 2, true)}
            </Row>
            <Row label="Per change · D/J">{pct(c.per_changed_slot, 2, true)}</Row>
            <Row label="Per pick · D/K">{pct(c.D_over_K, 2, true)}</Row>
          </div>
          <p>
            Fixed-horizon labels ignore stops, admission and fees. Only the ledger measures realised
            P&amp;L.
          </p>
        </section>
      </div>
    </div>
  )
}

export function Review({
  simulationTabs,
  data,
  pick,
  result,
  reveal,
  hide,
  back,
  labFee,
  labFees,
  section: view,
  change: set,
}: Props) {
  const simulation = view === 'Portfolio Simulation'
  const historical = view === 'Historical Evidence'
  const validation = view === 'Validation' || view === 'Synthetic preview'
  const sections = (
    <Segments
      label="Review section"
      items={views}
      value={simulation || validation ? 'Historical Evidence' : view}
      set={set}
    />
  )
  if (validation)
    return (
      <Validation
        key={view}
        preview={view === 'Synthetic preview'}
        openPreview={() => set('Synthetic preview')}
      >
        {sections}
      </Validation>
    )
  if (simulation) return <Simulation {...simulationTabs}>{sections}</Simulation>
  return (
    <>
      <Head
        title={
          historical
            ? 'Did the ranking improve selection?'
            : view === views[0]
              ? 'What did the decision deliver?'
              : 'How do the simulated books compare?'
        }
        sub={
          historical ? (
            'No conclusive improvement over residual momentum. These five-session returns exclude costs.'
          ) : view === views[0] ? (
            result ? (
              <>
                <strong className={tone(result.attribution.full)}>
                  Full book {money(result.attribution.full)}.
                </strong>{' '}
                {result.ticket
                  ? 'Stock B contributed ' + money(result.ticket.net) + ' after fees.'
                  : 'The gate prevented entry. No trade or loss was booked.'}
              </>
            ) : pick ? (
              'The order decision is frozen. Reveal the result to see what happened.'
            ) : (
              'Vote on the desk before opening the simulated result.'
            )
          ) : (
            'The lab uses an independent 31-session fixture. Its fees affect only these eleven books.'
          )
        }
      >
        {sections}
      </Head>
      {historical ? (
        <HistoricalEvidence />
      ) : view === 'Synthetic Research Lab' ? (
        <ResearchLab fee={labFee} set={labFees} />
      ) : result && pick ? (
        <Attribution pick={pick} result={result} hide={hide} />
      ) : (
        <section className="panel pad stack locked">
          <div className="row">
            <h2>{pick ? 'Investment Decision Memo' : 'Record the committee vote'}</h2>
            <span className="inline lock">
              <LockKeyhole /> Outcome hidden
            </span>
          </div>
          {pick ? (
            <Memo data={data} pick={pick} />
          ) : (
            <p>Choose A, B or cash on the Portfolio Desk to open the signal-close memo.</p>
          )}
          <div className="row">
            <button className="secondary" onClick={back}>
              <ArrowLeft /> Portfolio Desk
            </button>
            {pick && (
              <button className="primary" onClick={reveal}>
                <ReceiptText /> Reveal decision attribution
              </button>
            )}
          </div>
        </section>
      )}
    </>
  )
}

export function CommitteePrint({
  id,
  data,
  pick,
  result,
}: {
  id: string
  data: Decision
  pick: Pick
  result: Result | null
}) {
  return (
    <article className="print-sheet">
      <div className="row print-head">
        <strong>FORTITUDE · Portfolio Intelligence</strong>
        <b>SYNTHETIC / CASE {id}</b>
      </div>
      <h1>Investment Decision Memo</h1>
      <p>
        Investment committee · Five-session rebalance · {data.selections.F.length} slots · Two stocks up{' '}
        {pct(data.momentum, 0)} over 60 sessions
      </p>
      <Memo data={data} pick={pick} />
      {result ? (
        <>
          <h2>Realised execution · {result.title}</h2>
          <ExecutionFacts result={result} pick={pick} />
          <Matched result={result} />
          <p>
            Mean exposure uses confirmed closing observations.{' '}
            {result.ticket
              ? 'Ticket and book returns include both sides of the trade.'
              : 'The ungated result is a separate comparison. The gated book placed no orders.'}
          </p>
        </>
      ) : (
        <div className="print-lock">
          <h2>Signal only · Outcome hidden</h2>
          <p>
            This memo uses only signal-close inputs. Execution and portfolio comparisons remain sealed
            until explicit reveal.
          </p>
        </div>
      )}
      <div className="print-end">
        Synthetic C2C decision · C2B portfolio ledger · INR · Assumed fills · Illustrative decisions only
      </div>
    </article>
  )
}
