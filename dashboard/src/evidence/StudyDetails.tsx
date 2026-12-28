import { AlertTriangle, GitFork, Microscope, ShieldCheck, Landmark } from 'lucide-react'
import { dateLabel, num } from '../math/format'
import { Metric, Row } from '../ui/base'
import { study, findings, verdicts, type Policy, type Gate } from './development'
import { bp } from './Estimates'

function DecisionSide({ data: g, label }: { data: Gate; label: string }) {
  return (
    <section className="panel pad gate-outcomes">
      <div className="row">
        <h2>{label}</h2>
        <span className="mono">{g.signals} signals</span>
      </div>
      <div className="row gate-means">
        <Metric label="Gross F · mean" cls={g.grossF < 0 ? 'loss' : 'aqua'}>
          {bp(g.grossF)}
        </Metric>
        <Metric label="Positive F baskets">
          {g.positive} / {g.observed}
        </Metric>
        <Metric label="F observed">
          {g.observed} / {g.signals}
        </Metric>
      </div>
      <div className="row">
        <b>Elevated next-session variance</b>
        <strong>{g.rate.toFixed(1)}%</strong>
      </div>
      <div className="track" aria-hidden>
        <i style={{ width: g.rate + '%' }} />
      </div>
      <small>
        {g.high} of {g.next} observed regular sessions exceeded the signal’s variance cutoff.
      </small>
    </section>
  )
}

export function MarketGate({ policy }: { policy: Policy }) {
  const d = findings[policy]
  return (
    <>
      <div className="study-grid gate-grid">
        <DecisionSide data={d.admit} label="Simple gate · Admitted" />
        <DecisionSide data={d.veto} label="Simple gate · Vetoed" />
      </div>
      <section className="panel pad gate-detail">
        <div>
          <span className="kicker">Vetoed baskets · Five sessions</span>
          <h2>What would the gate have missed?</h2>
          <Row label={d.veto.positive + ' missed rebounds · mean'} cls="aqua">
            {bp(d.missedMean)}
          </Row>
          <Row label={d.negative + ' negative baskets avoided · mean'} cls="loss">
            {bp(d.avoidedMean)}
          </Row>
          <small>
            Only {d.veto.observed} of {d.veto.signals} vetoes had complete opening prices for every pick.
            These are hypothetical F outcomes before the gate.
          </small>
        </div>
        <div>
          <h3 className="amber">
            <AlertTriangle /> F5 · {verdicts.F5.verdict}
          </h3>
          <p>
            Elevated variance was more frequent after vetoes, but {d.veto.signals} vetoes fall below the{' '}
            {study.minimumInference}-cohort minimum for inference. The frequency difference has no
            reliable interval.
          </p>
          <p>
            Each variance observation needs the next regular grid. Each F basket needs two scheduled
            opens for every pick. Their sample sizes differ.
          </p>
        </div>
      </section>
      <p className="explain">
        <ShieldCheck /> The simple rule vetoes only when realised variance exceeds its prior 80th
        percentile and breadth is below 40%. It requires 100 valid variance observations in the preceding
        126 regular sessions. Missing evidence is a separate condition.
      </p>
    </>
  )
}

function Level({ name, n }: { name: string; n: number }) {
  return (
    <div className="level">
      <div className="row">
        <span>{name}</span>
        <strong>
          {n} / {study.scheduled}
        </strong>
      </div>
      <div className="track" aria-hidden>
        <i style={{ width: (100 * n) / study.scheduled + '%' }} />
      </div>
    </div>
  )
}

export function Coverage({ policy }: { policy: Policy }) {
  const d = findings[policy]
  return (
    <div className="study-grid coverage-grid">
      <section className="panel pad branch-panel">
        <div className="row">
          <h2>Research coverage</h2>
          <small>{policy} · Formation</small>
        </div>
        <Level name="Scheduled signals" n={study.scheduled} />
        <Level name="Four stock factors · ≥60 labels" n={d.four} />
        <div className="fork-label">
          <GitFork /> Independent checks on the same pool
        </div>
        <div className="branches">
          <div aria-label="Market input branch" role="group">
            <h3>Market evidence</h3>
            <Level name="Current inputs" n={d.current} />
            <Level name="Simple gate history" n={d.history} />
          </div>
          <div aria-label="Pre-gate branch" role="group">
            <h3>Pre-gate choices</h3>
            <Level name="In-period F/B plans" n={d.planned} />
            <Level name="Measurable F/B" n={d.measured} />
          </div>
        </div>
        <p>
          F/B compares the four-factor and F1-only selections before any market gate. It can be measured
          without the market vector or gate history.
        </p>
      </section>
      <section className="panel pad branch-read">
        <span className="kicker">Intersection · {policy}</span>
        <h2>{d.measurableGate} dates meet both tests</h2>
        <p>
          Of the {d.measured} measurable choices, {d.withMarket.count} had current market data. Of those,{' '}
          {d.measurableGate} also had sufficient history for the simple rule.
        </p>
        <Row label="Scheduled dates inside the boundary">
          {study.mature} / {study.scheduled}
        </Row>
        <Row label="Four-factor signals outside the boundary">{d.four - d.planned}</Row>
        <Row label="Incomplete F/B comparisons">{d.planned - d.measured}</Row>
        <Row label="Observed stock endpoint pairs">
          {num(d.endpoints.observed, 0)} / {num(d.endpoints.eligible, 0)}
        </Row>
        <small>
          One scheduled exit crossed the development boundary. Only the 58/60 policy had four-factor
          support on that date. The endpoint count covers mature stock observations.
        </small>
      </section>
    </div>
  )
}

export function Methodology() {
  return (
    <>
      <div className="study-grid study-method">
        <section className="panel pad stack">
          <h2>
            <Microscope /> Population and measurement
          </h2>
          <div>
            <Row label="Development · IST">
              {dateLabel(study.from, true)} – {dateLabel(study.to, true)}
            </Row>
            <Row label="First scheduled study signal">{dateLabel(study.firstSignal, true)}</Row>
            <Row label="Retained provider labels">{study.labels}</Row>
            <Row label="Missing sessions / broken pairs">
              {study.missingSessions} / {study.brokenPairs}
            </Row>
          </div>
          <p>
            R3B uses a provisional, unranked internal pool. At least 60 names need all four scores. The
            primary rule requires 60 aligned live pairs in 60 sessions. The sensitivity allows 58.
            Neither bridges missing moves.
          </p>
          <p>
            F averages four local ranks. B ranks by F1 on the same positive shortlist. M uses a separate
            positive momentum screen. Each uses a top-30% ceiling and up to ten picks.
          </p>
          <p>
            Each date has equal weight. F − B divides added minus displaced price changes by planned
            slots. The study compares as-stored opens at t+1 and t+6. It excludes costs, stops, funding
            and admission.
          </p>
        </section>
        <section className="panel pad stack">
          <h2>
            <Landmark /> What the data can support
          </h2>
          <div className="method-warning">
            <span className="kicker">C3B · Execution unavailable</span>
            <p>
              {study.verifiedKeys} verified dated exchange keys. The formal liquidity-ranked universe
              could not be formed. C3C reports a separate exploratory simulation with assumed fills.
              Verified execution remains unavailable.
            </p>
          </div>
          <p>
            Historical membership, survivor selection, identity after gaps and an independent
            synchronized benchmark remain unresolved. Split and bonus adjustments, distributions and
            rupee turnover are unverified. Recorded prices alone cannot establish tradable fills or
            economic returns.
          </p>
          <p>
            IC needs at least ten observations and 80% of the fixed population. The primary 95% intervals
            use Bartlett HAC with four cohort lags. The alternative uses 2,000 paired moving-block draws
            of 20 live steps.
          </p>
          <p>
            Each exploratory verdict requires a strict HAC interval excluding zero and matching direction
            under 58/60. Multiple testing was unadjusted. All five findings remain inconclusive.
          </p>
        </section>
      </div>
    </>
  )
}
