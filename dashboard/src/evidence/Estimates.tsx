import { useState } from 'react'
import { ArrowDownRight, ArrowUpRight, Info } from 'lucide-react'
import { num } from '../math/format'
import { composition, findings, ranks, verdicts } from './development'
import type { Method, Estimate, Policy, Population, Rank } from './development'

export const signedValue = (value: number, digits = 2) =>
  (value < 0 ? '−' : value > 0 ? '+' : '') + num(Math.abs(value), digits)
export const bp = (value: number) => signedValue(value) + ' bp'
const ci = (bounds: readonly number[], digits = 2) =>
  bounds.map((v) => signedValue(v, digits)).join(' to ')
type PlotProps = { policy: Policy; method: Method }
type PlotRow = { key: string; name: string; value: Estimate | null }

const names: Record<Rank, string> = {
  M: 'Momentum',
  F1: 'Residual',
  F2: 'Durability',
  F3: 'Defence',
  F4: 'Recovery',
}
const descriptions: Record<Rank, string> = {
  M: 'Conventional momentum is the reference. The shortlist still uses the positive F1 screen, including for this row.',
  F1: 'F1 defines the shortlist. Its verdict uses the separately measurable B minus M spread per ten slots, which includes one extra zero per policy.',
  F2: 'The full-panel association is positive under the strict rule. Its prespecified shortlist interval includes zero. One favourable estimate cannot establish durability.',
  F3: 'The shortlist association changes sign across the two policies. The study also found insufficient evidence of protection during declines.',
  F4: 'The sensitivity full-panel estimate is positive. The strict shortlist interval still covers both positive and negative associations.',
}

// Bounds, point and zero all use the same fixed scale within a panel, across
// policies and methods. Exact numeric alternatives are always visible.
function Whisker({
  value,
  method,
  min,
  max,
}: {
  value: Estimate
  method: Method
  min: number
  max: number
}) {
  const x = (v: number) => (100 * (v - min)) / (max - min) + '%'
  const bounds = value[method]
  return (
    <span className="whiskers" aria-hidden>
      <i className="point-zero" style={{ left: x(0) }} />
      <i
        className="span-ci"
        style={{
          left: x(bounds[0]),
          width: (100 * (bounds[1] - bounds[0])) / (max - min) + '%',
        }}
      />
      <i className="point" style={{ left: x(value.mean) }} />
    </span>
  )
}

function RangePlot({
  rows,
  method,
  min,
  max,
  digits = 2,
  selected,
  select,
}: {
  rows: PlotRow[]
  method: Method
  min: number
  max: number
  digits?: number
  selected?: Rank
  select?: (key: Rank) => void
}) {
  const points = [min, (min + max) / 2, max]
  return (
    <div className={'range-plot ' + (select ? 'selectable' : '')}>
      <div className="range-row range-head" aria-hidden>
        <span>{select ? 'Ranking' : 'Series'}</span>
        <div className="range-scale">
          {points.map((v) => (
            <span key={v}>{v === 0 ? '0' : signedValue(v, digits === 4 ? 2 : 0)}</span>
          ))}
        </div>
        <span>Mean</span>
        <span>{method} 95%</span>
      </div>
      {rows.map(({ key, name, value }) => {
        const bounds = value?.[method]
        const content = (
          <>
            <span className="range-name">
              <b>{key}</b>
              {name}
            </span>
            {value && bounds ? (
              <>
                <Whisker value={value} method={method} min={min} max={max} />
                <strong>{signedValue(value.mean, digits)}</strong>
                <span className="bounds">
                  <span className="accessible">{method} 95% interval </span>
                  {ci(bounds, digits)}
                </span>
              </>
            ) : (
              <span className="screen-only">Screen only · No shortlist IC</span>
            )}
          </>
        )
        return select ? (
          <button
            key={key}
            className="range-row"
            aria-pressed={key === selected}
            onClick={() => select(key as Rank)}
          >
            {content}
          </button>
        ) : (
          <div key={key} className="range-row">
            {content}
          </div>
        )
      })}
    </div>
  )
}

function Composition() {
  const { shared, extra } = composition
  const wider = findings['58/60']
  return (
    <section className="panel pad composition">
      <div className="split-story">
        <span className="kicker">Post-result comparison</span>
        <h2>Why did the sign change?</h2>
        <p>
          The 58/60 policy averaged <strong>{bp(wider.spreads.FB.mean)}</strong> over {wider.measured}{' '}
          dates. Its deficit widened on the {shared.count} shared dates. The {extra.count} additional
          dates lifted the overall mean.
        </p>
      </div>
      <div className="split-chart">
        <div className="row">
          <small>F − B · gross bp</small>
          <small>Measurable dates</small>
        </div>
        {(
          [
            ['60/60 · Shared', shared.strict, shared.count],
            ['58/60 · Shared', shared.sensitivity, shared.count],
            ['58/60 · Added', extra.sensitivity, extra.count],
          ] as const
        ).map(([label, v, n]) => (
          <div className="mini-row" key={label}>
            <span>{label}</span>
            <span className="delta-track" aria-hidden>
              <i
                style={{
                  left: 50 + (Math.min(v, 0) * 50) / 30 + '%',
                  width: (Math.abs(v) * 50) / 30 + '%',
                }}
                className={v < 0 ? 'loss' : 'aqua'}
              />
            </span>
            <b className={v < 0 ? 'loss' : 'aqua'}>{signedValue(v)}</b>
            <b>{n}</b>
          </div>
        ))}
      </div>
      <div>
        <h3>Market data changes the sample</h3>
        <p>
          At 58/60, F − B averaged {bp(wider.withMarket.mean)} with current market inputs (
          {wider.withMarket.count} dates) and {bp(wider.withoutMarket.mean)} without them (
          {wider.withoutMarket.count}). This split cannot predict the effect of repairing missing data.
        </p>
      </div>
    </section>
  )
}

export function Strategies({ policy, method }: PlotProps) {
  const d = findings[policy]
  const spread = d.spreads.FB
  return (
    <>
      <div className="study-grid comparisons">
        <section className="panel pad question">
          <div className="row">
            <span className="kicker">{policy === '60/60' ? 'Primary' : 'Sensitivity'} · F − B</span>
            <span className="status">Inconclusive</span>
          </div>
          <div className={'finding ' + (spread.mean < 0 ? 'loss' : 'aqua')}>
            {spread.mean < 0 ? <ArrowDownRight /> : <ArrowUpRight />}
            {bp(spread.mean)}
          </div>
          <div className="spread-interval">
            <div className="mono">
              {method} 95% · {ci(spread[method])} bp
            </div>
            <Whisker value={spread} method={method} min={-70} max={70} />
            <div className="range-scale" aria-hidden>
              <span>−70 bp</span>
              <span>0</span>
              <span>+70 bp</span>
            </div>
          </div>
          <p>
            {policy === '60/60'
              ? 'Four-factor selection trailed F1 alone. The interval includes zero, so the data do not establish a benefit from reranking.'
              : 'The wider sample also has an interval spanning zero. The 60/60 primary result remains ' +
                bp(findings['60/60'].spreads.FB.mean) +
                '.'}
          </p>
          <div className="choice-counts">
            <span>
              Measured
              <b>
                {d.measured} / {d.planned}
              </b>
            </span>
            <span>
              F beat B
              <b>
                {d.positive} / {d.measured}
              </b>
            </span>
            <span>
              Median<b>{bp(d.median)}</b>
            </span>
          </div>
        </section>
        <section className="panel pad levels">
          <div className="row">
            <h2>Five-session baskets</h2>
            <small>{d.measured} common dates · Gross bp</small>
          </div>
          <RangePlot
            min={0}
            max={180}
            method={method}
            rows={[
              { key: 'F', name: 'Four factors', value: d.baskets.F },
              { key: 'B', name: 'F1 only', value: d.baskets.B },
              { key: 'M', name: 'Momentum', value: d.baskets.M },
            ]}
          />
          <div className="spreads">
            {(['FB', 'FM', 'BM'] as const).map((key) => (
              <div key={key}>
                <small>
                  {key[0]} − {key[1]}
                </small>
                <b className={d.spreads[key].mean < 0 ? 'loss' : 'aqua'}>{bp(d.spreads[key].mean)}</b>
                <span>{ci(d.spreads[key][method])}</span>
              </div>
            ))}
          </div>
          <small className="study-caption">
            The point marks the mean. Lines show 95% intervals. The three spreads use the same complete
            dates.
          </small>
        </section>
      </div>
      <Composition />
    </>
  )
}

function endpoint(key: Rank) {
  if (key === 'M') return 'Reference series'
  const row = verdicts[key]
  if (key === 'F1') return 'B − M · ' + bp(row.strict) + ' · HAC 95% ' + ci(row.hac) + ' bp'
  return 'Shortlist IC · ' + signedValue(row.strict, 4) + ' · HAC 95% ' + ci(row.hac, 4)
}
export function Factors({ policy, method }: PlotProps) {
  const [key, choose] = useState<Rank>('F2')
  const d = findings[policy]
  const plot = (population: Population, label: string) => (
    <section className="panel pad">
      <div className="row">
        <h2>{label}</h2>
        <small>{d.measured} dates · Mean IC</small>
      </div>
      <RangePlot
        rows={ranks.map((rank) => ({ key: rank, name: names[rank], value: population[rank] }))}
        min={-0.05}
        max={0.05}
        method={method}
        digits={4}
        selected={key}
        select={choose}
      />
    </section>
  )
  return (
    <>
      <div className="study-grid">
        {plot(d.full, 'Full panel')}
        {plot(d.shortlist, 'Positive F1 shortlist')}
      </div>
      <section className="panel pad factor-note">
        <div aria-live="polite">
          <span className="kicker">
            {key === 'M' ? 'Comparator' : 'Predeclared test · 60/60'} · {key}
          </span>
          <h3>{endpoint(key)}</h3>
          <p>{descriptions[key]}</p>
        </div>
        <div>
          <h3>Exploratory verdicts</h3>
          <div className="verdicts">
            {(['F1', 'F2', 'F3', 'F4', 'F5'] as const).map((k) => (
              <span key={k}>
                <b>{k}</b> {verdicts[k].verdict}
              </span>
            ))}
          </div>
          <small>
            F5 tests market admission separately. Changing the displayed interval leaves the published
            verdicts fixed.
          </small>
        </div>
      </section>
      <p className="explain">
        <Info /> Select a ranking to inspect its test. Spearman IC measures how closely a stock’s rank
        matches its rank by subsequent five-session price change. Positive values favour higher-ranked
        names. IC has no units.
      </p>
    </>
  )
}
