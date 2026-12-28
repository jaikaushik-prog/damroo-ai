import { useState } from 'react'
import type { Decision } from '../engine/views'
import { gates } from '../engine/load'
import { CircleAlert, ShieldCheck } from 'lucide-react'
import type { Fee } from '../engine/contract'
import { caps, halt, loss, plannedRisk, reverse } from '../math/stress'
import { inr, pct } from '../math/format'
import { Fees, Head, Metric, Row, Segments, Slider } from '../ui/base'

const modes = ['Single position', 'Reverse portfolio stress'] as const
export function Risk({ data, fee, setFee }: { data: Decision; fee: Fee; setFee: (fee: Fee) => void }) {
  const [mode, change] = useState<(typeof modes)[number]>(modes[0])
  const [price, setPrice] = useState(94),
    [late, setLate] = useState(85),
    [count, setCount] = useState(1)

  const [stale, setStale] = useState(false)
  const portfolio = mode === modes[1],
    limits = caps(fee),
    quantity = Math.min(...limits)
  const { series, first } = reverse(late, fee)
  const values = portfolio ? series : Array.from({ length: 31 }, (_, i) => loss(95 - i / 2, fee))
  const index = portfolio ? count : (95 - price) * 2
  const now = values[index],
    nav = 100_000_000 - now
  const planned = plannedRisk(fee)
  const boundary = portfolio ? 8_000_000 : 500_000
  const scale = Math.max(...values, boundary) * 1.14
  const status = portfolio
    ? stale
      ? 'Unconfirmed'
      : halt(nav, false)
        ? 'Halt triggered'
        : 'Below halt'
    : now > boundary
      ? 'Over budget'
      : 'Within budget'
  return (
    <>
      <Head
        title={portfolio ? 'When would the portfolio halt?' : 'How much can we lose beyond the stop?'}
        sub={
          <>
            <strong className={stale && portfolio ? 'amber' : now > boundary ? 'loss' : 'gain'}>
              {portfolio ? status : inr(-now / 100) + ' at a ' + inr(price) + ' sale.'}
            </strong>{' '}
            Independent sandbox · ₹10 lakh peak · ₹100 entry · ₹95 stop. Separate from case fees.
          </>
        }
      >
        <div className="inline">
          <Fees scope="Sandbox" fee={fee} set={setFee} />
        </div>
      </Head>
      <div className="layout exposure">
        <aside className="panel pad stack">
          <div className="row">
            <h2>How much can we allocate?</h2>
            <ShieldCheck className="gain" />
          </div>
          <p>The lowest of these three limits sets the share count at the signal close.</p>
          <div>
            {limits.map((n, i) => (
              <div key={i} className={'constraint ' + (n === quantity ? 'gain' : '')}>
                <Row
                  label={['0.5% risk · including fees', '10% capital cap', '0.5% median turnover'][i]}
                >
                  {n === quantity ? 'Binding · ' : ''}
                  {n} shares
                </Row>
                <div className="track">
                  <i style={{ width: (100 * n) / Math.max(...limits) + '%' }} />
                </div>
              </div>
            ))}
          </div>
          <div className="scoreline row">
            <Metric label="Sandbox size" cls="gain">
              {quantity} shares
            </Metric>
            <Metric label="At limit">{inr(quantity * 102, 0)}</Metric>
          </div>
          <div>
            <Row label="ATR14 · stop distance">₹2.50 · ₹5.00</Row>
            <Row label="Limit · 102% of close">₹102.00</Row>
            <Row label="Median traded value">₹1,83,60,000</Row>
          </div>
          <small>
            Risk ceiling = ₹5,000 ÷ (₹5 + two fees at the ₹102 limit). Gap losses can exceed that budget.
          </small>
        </aside>
        <section className="panel pad stack">
          <h2>What happens at the exit?</h2>
          <div className="row">
            <Segments label="Stress mode" items={modes} value={mode} set={change} />
            <span
              className={'status ' + (portfolio && stale ? 'amber' : now >= boundary ? 'loss' : 'gain')}
            >
              {status}
            </span>
          </div>
          <div className="row">
            <Metric
              label={
                portfolio
                  ? stale
                    ? 'Indicative drawdown'
                    : 'Confirmed closing drawdown'
                  : 'Net loss · both fees'
              }
              cls="loss"
            >
              {portfolio ? pct(-now / 100_000_000, 3) : inr(-now / 100)}
            </Metric>
            <Metric
              label={portfolio ? (stale ? 'Estimated NAV' : 'Closing NAV') : 'Stop overshoot per share'}
            >
              {portfolio ? inr(nav / 100) : inr(95 - price)}
            </Metric>
            <Metric label={portfolio ? 'Min. delayed for 8%' : 'Risk budget'}>
              {portfolio ? (first < 0 ? 'Never' : first + ' of 10') : inr(5000, 0)}
            </Metric>
          </div>
          <div>
            <div className="stress" role="group" aria-label="Loss sensitivity">
              {values.map((v, i) => {
                const label = portfolio
                  ? i + ' late · ' + pct(-v / 100_000_000, 3)
                  : inr(95 - i / 2) + ' sale · ' + inr(-v / 100)
                return (
                  <button
                    key={i}
                    className={(v >= boundary ? 'breach ' : '') + (index === i ? 'current' : '')}
                    aria-pressed={index === i}
                    onClick={() => (portfolio ? setCount(i) : setPrice(95 - i / 2))}
                    title={label}
                    aria-label={label}
                  >
                    <span style={{ height: (100 * v) / scale + '%' }} />
                  </button>
                )
              })}
              <div className="boundary" style={{ bottom: (100 * boundary) / scale + '%' }}>
                <b>{portfolio ? '8% halt' : '₹5,000 budget'}</b>
              </div>
            </div>
            <div className="row mono">
              <span>{portfolio ? '0 delayed' : '₹95 sale'}</span>
              <span>{portfolio ? '10 delayed' : '₹80 sale'}</span>
            </div>
          </div>
          {portfolio ? (
            <>
              <div className="split">
                <Slider
                  label="Delayed exits"
                  min={0}
                  max={10}
                  value={count}
                  display={count + ' / 10'}
                  set={setCount}
                />
                <Slider
                  label="Delayed sale price"
                  min={75}
                  max={92}
                  step={0.5}
                  value={late}
                  display={inr(late)}
                  set={setLate}
                />
              </div>
              <label className="inline">
                <input type="checkbox" checked={stale} onChange={(e) => setStale(e.target.checked)} />{' '}
                Illustrate an unconfirmed close
              </label>
              <p>
                Immediate exits at ₹92 · {10 - count}. Delayed exits at {inr(late)} · {count}. The
                threshold assumes all sales complete and the close is confirmed.
              </p>
              {stale && (
                <p className="amber">
                  Illustrative stale mark override. This estimate cannot confirm a halt, update the peak
                  or admit new risk.
                </p>
              )}
            </>
          ) : (
            <>
              <Slider
                label="First executable price"
                min={80}
                max={95}
                step={0.5}
                value={price}
                display={inr(price)}
                set={setPrice}
              />
              <div className="callout">
                <h3>Gap through stop</h3>
                <div className="row vs">
                  <span>
                    Planned risk <strong>{inr(-planned / 100)}</strong>
                  </span>
                  <span>
                    Simulated <strong className="loss">{inr(-now / 100)}</strong>
                  </span>
                  <span>
                    {now >= planned ? 'Above plan' : 'Below plan'}{' '}
                    <strong>{inr(Math.abs(now - planned) / 100)}</strong>
                  </span>
                </div>
                <p>
                  The stop triggers an exit. If the first tradable quote is {inr(price)}, the extra loss
                  is {inr((95 - price) * quantity)} before fees. A blocked exit stays queued across bars
                  and sessions.
                </p>
              </div>
            </>
          )}
        </section>
      </div>
      <GatePanel data={data} />
      <div className="layout notes">
        <section className="panel pad">
          <h3>
            <CircleAlert /> Confirmed closing halt
          </h3>
          <p>
            At or below 92% of the confirmed peak, cancel buys and queue liquidation at the next tradable
            opens. No restart within the block. A stale mark freezes new risk and peak updates. Prior
            exit obligations remain.
          </p>
        </section>
        <section className="panel pad">
          <h3>HMM regime · Unavailable</h3>
          <p>C2C uses presets. A fitted regime series and stress forecast remain unavailable.</p>
        </section>
      </div>
    </>
  )
}

const choices = {
  preset: 'Case preset',
  supplied: 'Admission',
  veto: 'Simple veto',
  missing: 'No current data',
  short: 'Short history',
}
type Example = keyof typeof choices
const description = {
  preset:
    'The C2C case supplies a market flag after selection. No model estimate or fallback is inferred.',
  supplied:
    'The supplied synthetic HMM gate admits. The simple comparator lacks history and abstains. The trace cannot be represented by C2B v1.',
  veto: 'The simple rule takes over. Variance exceeds its prior 80th percentile and breadth is below 40%. This is a deliberate veto.',
  missing:
    'The current market vector is unavailable. All books abstain from new exposure, including the ungated comparator.',
  short:
    'The current vector exists. With no HMM and fewer than 100 usable prior grids in 126, F5 abstains. The ungated comparator can still enter.',
}
function GatePanel({ data }: { data: Decision }) {
  const [key, set] = useState<Example>('preset')
  const trace = key === 'preset' ? null : gates[key]
  const state = trace?.decision ?? (data.gate ? 'ADMIT' : 'DISCRETIONARY_BLOCK')
  return (
    <section className="panel pad stack admission">
      <div className="row">
        <h2>Should we take new risk?</h2>
        <Segments
          label="Market gate example"
          items={Object.keys(choices) as Example[]}
          value={key}
          set={set}
          render={(k) => choices[k]}
        />
      </div>
      <div className="layout" aria-live="polite">
        <div>
          <span className="eyebrow">
            {trace ? 'R3A · Separate synthetic gate example' : 'F5 · Current C2C case'}
          </span>
          <h3 className={state === 'ADMIT' ? 'gain' : state === 'ABSTAIN' ? '' : 'amber'}>{state}</h3>
          <p>{description[key]} Ranking and existing exits are unchanged.</p>
        </div>
        <div>
          <Row label="Source">{trace?.source ?? 'C2C preset'}</Row>
          <Row label="Fallback">{trace?.fallback ?? 'None'}</Row>
          <Row label="Missing reason">{trace?.missing_reason ?? 'None'}</Row>
          <Row label="Current market">{trace?.market_available === false ? 'Missing' : 'Available'}</Row>
        </div>
      </div>
    </section>
  )
}
