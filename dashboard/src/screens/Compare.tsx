import { useState } from 'react'
import { ArrowLeft, ArrowUpRight, Check, LockKeyhole, RotateCcw } from 'lucide-react'
import { factors, type Factor } from '../engine/keys'
import type { Decision } from '../engine/views'
import type { Result } from '../engine/load'
import { explain } from '../math/compare'
import { inr, num, pct, signed, tone } from '../math/format'
import { examples, type Example } from '../math/paths'
import { Head, Metric, Row } from '../ui/base'

import { names, questions, rationale } from '../math/decision'
export function Compare({
  initialOmission,
  onOmission,
  data: d,
  result,
  back,
  inspect,
}: {
  initialOmission?: boolean
  onOmission?: (v: boolean) => void
  data: Decision
  result: Result | null
  back: () => void
  inspect: (e: Example) => void
}) {
  const [active, enable] = useState<Factor[]>(initialOmission ? ['f1', 'f3', 'f4'] : [...factors])
  function set(choices: Factor[]) {
    enable(choices)
    onOmission?.(choices.length === 3 && !choices.includes('f2'))
  }
  const { a, b, delta } = explain(d, active)
  const omitted = explain(d, ['f1', 'f3', 'f4'])
  const official = rationale(d)
  const together = d.selections.F.filter((id) => d.selections.B.includes(id))
  const changed = d.selections.F.filter((id) => !together.includes(id))
  const out = d.selections.B.filter((id) => !together.includes(id))
  const choice = result?.choice
  return (
    <>
      <Head
        title="Which stock shows stronger momentum?"
        sub={
          <span aria-live="polite">
            {Math.abs(delta) < 1e-8 ? (
              'The two candidates tie on the active factors.'
            ) : (
              <>
                <strong className={delta > 0 ? 'amber' : 'blue'}>
                  Stock {delta > 0 ? 'B' : 'A'} leads by {num(Math.abs(delta))} points.
                </strong>{' '}
                {active.length === 4
                  ? 'Durability gives B its largest advantage.'
                  : active.length === 3 && !active.includes('f2')
                    ? 'Removing durability reverses the ranking. The official decision stays fixed.'
                    : 'The local weights change the scores only.'}
              </>
            )}
          </span>
        }
      >
        <button className="secondary" onClick={back}>
          <ArrowLeft /> Decision ticket
        </button>
      </Head>
      <div className="panel method">
        {(['M', 'B', 'F'] as const).map((k, i) => (
          <div key={k}>
            <small>
              {['Conventional momentum', 'F1 only', 'Full strategy'][i]} · {k}
            </small>
            <div className="row">
              <h2 className={d.selections[k][9] === 'A' ? 'blue' : 'amber'}>
                Stock {d.selections[k][9]}
              </h2>
              <span>
                {k === 'M'
                  ? 'Raw tie · ID order'
                  : k === 'B'
                    ? num(a.ranks.f1 * 100, 0) + ' vs ' + num(b.ranks.f1 * 100, 0)
                    : 'Four ranks'}
              </span>
            </div>
          </div>
        ))}
        <div>
          <small>F5 · Admission only · 0 pts</small>
          <h2 className={d.gate ? 'gain' : 'amber'}>{d.gate ? 'Entry allowed' : 'Veto · no entry'}</h2>
        </div>
      </div>
      <div className="layout">
        <section className="panel pad stack compare-body">
          <div className="row">
            <h2>What drives the lead?</h2>
            <div className="row toggles">
              <button className="link" onClick={() => set([...factors])}>
                <RotateCcw /> Equal weights
              </button>
              <div className="inline">
                <button className="secondary" onClick={() => set(['f1'])}>
                  F1 only
                </button>
                <button className="secondary" onClick={() => set(['f1', 'f3', 'f4'])}>
                  Omit F2
                </button>
              </div>
            </div>
          </div>
          <p>
            Active factors split 100% on a fixed shortlist of {d.ranking.length}. The edge shows which
            stock gains points.
          </p>
          <div className="scoreline row" aria-live="polite">
            <Metric label="Stock A · points" cls="blue">
              {num(a.total)}
            </Metric>
            <Metric label="Stock B · points" cls="amber">
              {num(b.total)}
            </Metric>
            <Metric label="Illustrative lead" cls="gain">
              {Math.abs(delta) < 1e-8 ? 'Tie' : (delta > 0 ? 'B' : 'A') + ' +' + num(Math.abs(delta))}
            </Metric>
          </div>
          <div className="tablewrap">
            <div className="factorlist">
              <div className="factor header">
                <span>Factor</span>
                <span>Percentile · A / B</span>
                <span>Weight</span>
                <span>A pts</span>
                <span>B pts</span>
                <span>Edge</span>
              </div>
              {factors.map((key, i) => {
                const checked = active.includes(key)
                const weight = checked ? (active.length === 4 ? d.weights[key] : 1 / active.length) : 0
                const va = a.ranks[key] * 100,
                  vb = b.ranks[key] * 100
                return (
                  <div className={'factor ' + (checked ? '' : 'muted')} key={key}>
                    <button
                      role="switch"
                      aria-checked={checked}
                      disabled={checked && active.length === 1}
                      onClick={() => set(checked ? active.filter((k) => k !== key) : [...active, key])}
                    >
                      <span className="check">{checked && <Check />}</span>
                      <span>
                        {key.toUpperCase()} · {names[i]}
                        <small>{questions[i]}</small>
                      </span>
                    </button>
                    <div>
                      {[va, vb].map((v, j) => (
                        <div key={j} className={'bar ' + (j ? 'amber' : 'blue')}>
                          <i>
                            <span style={{ width: v + '%' }} />
                          </i>
                          {num(v, 0)}
                        </div>
                      ))}
                    </div>
                    <span>{pct(weight, active.length === 3 ? 1 : 0)}</span>
                    <span className="blue">{num(va * weight)}</span>
                    <span className="amber">{num(vb * weight)}</span>
                    <b className={checked ? (vb > va ? 'amber' : 'blue') : ''}>
                      {checked ? (vb > va ? 'B ' : 'A ') : ''}
                      {signed(Math.abs(vb - va) * weight)}
                    </b>
                  </div>
                )
              })}
            </div>
          </div>
          <div className="callout">
            <p>
              <strong className="amber">B leads by {num(official.delta)} pts</strong> with all four
              factors. F2 contributes {signed((b.ranks.f2 - a.ranks.f2) * 100 * d.weights.f2)} pts. Omit
              F2 and <strong className="blue">A leads by {num(-omitted.delta)} pts</strong>, matching the
              O2 selection.
            </p>
          </div>
          <details className="method-details">
            <summary>How the scores work · Local percentiles</summary>
            <p>
              Each rank measures the stock’s position within the shortlist. Multiply it by 100 and the
              active weight for its contribution in points. These controls reweight the pair locally.
              Official omission ledgers in the Synthetic Research Lab use Python orders and fills. O1
              also removes the F1 screen.
            </p>
          </details>
        </section>
        <aside className="stack">
          <section className="panel pad stack">
            <h2>Who enters the portfolio?</h2>
            <div className="chips">
              {together.map((id) => (
                <span key={id}>{id}</span>
              ))}
            </div>
            <div>
              <Row label="Shared names">{together.length} / 10</Row>
              <Row label="Inserted" cls="amber">
                {changed.join(', ')}
              </Row>
              <Row label="Displaced" cls="blue">
                {out.join(', ')}
              </Row>
            </div>
            <div className="callout">
              <h3>F5 · Market gate</h3>
              <p>
                {questions[4]}{' '}
                <strong className={d.gate ? 'gain' : 'amber'}>{d.gate ? 'Admit' : 'Block'}.</strong> F5
                acts after selection and has zero ranking weight.
              </p>
            </div>
            <button className="link" onClick={() => inspect(examples[0])}>
              Inspect the 30-minute burst <ArrowUpRight />
            </button>
          </section>
          <section className="panel pad stack">
            <h2>Selection vs execution</h2>
            {choice && result ? (
              <>
                <div>
                  <Row label="Gross labels · A / B">
                    {pct(choice.labels.A)} / {pct(choice.labels.B)}
                  </Row>
                  <Row label="Gross per change · D/J">{pct(choice.per_changed_slot, 2, true)}</Row>
                  <Row label="Gross per pick · D/K">{pct(choice.D_over_K, 2, true)}</Row>
                  <Row label="Gross per slot · D/10">{pct(choice.D_over_10, 2, true)}</Row>
                </div>
                <p>Hypothetical five-session opening prices ignore costs, stops and the gate.</p>
                <div>
                  {(['M', 'B', 'F'] as const).map((k) => (
                    <Row
                      key={k}
                      label={k + ' · ledger net return'}
                      cls={tone(result.summary[k].net_return)}
                    >
                      {pct(result.summary[k].net_return, 3, true)}
                    </Row>
                  ))}
                </div>
                <small>Full book · {inr(result.summary.F.net_pnl, 2, true)} after charges</small>
              </>
            ) : (
              <>
                <p>
                  Gross choice attribution compares inserted and displaced stocks. The ledger includes
                  fees, funding, stops and admission.
                </p>
                <button className="secondary" onClick={back}>
                  <LockKeyhole /> Return to ticket
                </button>
              </>
            )}
          </section>
        </aside>
      </div>
    </>
  )
}
