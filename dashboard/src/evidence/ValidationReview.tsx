import { useEffect, useState, type ReactNode } from 'react'
import { FlaskConical, RotateCcw, Info } from 'lucide-react'
import { Head, Segments } from '../ui/base'
import { fees, slips, minima, times, key, type Setting } from './settings'
import { Option } from './Simulation'
import type { ValidationData } from './validation'
import type { HistoricalValidation } from './historicalValidation'
import { reference, type Strategy } from './validationSettings'
import { PerformanceReview, Robustness, RiskAndHalt, Confidence, Coverage } from './ValidationViews'

const tabs = ['Performance', 'Robustness', 'Drawdown & halt', 'Confidence', 'Coverage'] as const
type Tab = (typeof tabs)[number]

type Source = ValidationData | HistoricalValidation
async function loadPreview() {
  const [module, { parsePreview }] = await Promise.all([
    import('../../.generated/validation-preview.json?raw'),
    import('./validation'),
  ])
  return parsePreview(JSON.parse(module.default))
}
async function loadPublication() {
  const [module, { readHistorical }] = await Promise.all([
    import('../../.generated/c5b.json?raw'),
    import('./historicalValidation'),
  ])
  return readHistorical(module.default)
}

function Finding({ data }: { data: HistoricalValidation }) {
  const n = data.scenarios.size
  const profit = data.summary.left_profitable.positive
  const losses = [...data.scenarios.values()].filter(
    (s) => s.books.WG.net_return !== null && s.books.WG.net_return < 0,
  ).length
  return (
    <>
      <strong className="gain">
        WG earned a profit in {profit} of {n}
      </strong>{' '}
      and <strong className="loss">lost money in {losses}.</strong> It beat conventional momentum in{' '}
      {data.momentum.positive_lift.positive} of {n}.
    </>
  )
}

export function Validation({
  preview,
  openPreview,
  children,
}: {
  preview: boolean
  openPreview: () => void
  children: ReactNode
}) {
  // The parent keys this component by source. Never retain a result, setting,
  // partial load or error when moving between validation and the fixture.
  const [data, store] = useState<Source>()
  const [failed, fail] = useState(false)
  useEffect(() => {
    let active = true
    const pending = preview ? loadPreview() : loadPublication()
    pending
      .then((d) => {
        if (active) store(d)
      })
      .catch(() => {
        if (active) fail(true)
      })
    return () => {
      active = false
    }
  }, [preview])
  const history = data && 'summary' in data ? data : null
  const lead = history?.summary.positive_lift
  const title =
    history && lead
      ? 'WG beat W0 in ' +
        (lead.all_settings ? 'all ' + lead.positive : lead.positive + ' of ' + history.scenarios.size) +
        ' settings'
      : 'Historical validation'
  return (
    <>
      <Head
        title={preview ? 'Did group weighting improve returns?' : title}
        sub={
          preview ? (
            <>
              <strong className="amber">Synthetic preview · 2001–2002.</strong> All dates and results
              here are invented.
            </>
          ) : history ? (
            <Finding data={history} />
          ) : (
            'January 2022 – December 2023 · Descriptive historical simulation.'
          )
        }
      >
        {children}
      </Head>
      {failed ? (
        <p role="alert" className="panel pad loss">
          {preview
            ? 'Synthetic preview unavailable. Regenerate the local fixture.'
            : 'Historical validation unavailable. Rebuild with the approved C5B export. No substitute results are shown.'}
        </p>
      ) : data ? (
        <Workspace data={data} openPreview={openPreview} />
      ) : (
        <p role="status">Checking {preview ? 'the synthetic fixture' : 'the approved publication'}…</p>
      )}
    </>
  )
}

function Limitations({ data }: { data: HistoricalValidation }) {
  return (
    <section className="panel pad validation-notes" id="c5b-notes">
      <h2>Why is WG still experimental?</h2>
      <div>
        <p>
          <strong>Chosen after development.</strong> W0 gives each factor ¼. WG gives strength and
          durability ⅓ each, and shock defence and recovery ⅙ each. F5 still gates entry.
        </p>
        <p>
          <strong>One shared period.</strong> The {data.scenarios.size} settings use the same history.
          The primary comparison requires both a profit and a lead over W0. Sensitivities cannot replace
          it.
        </p>
        <p>
          <strong>Uncertain advantage.</strong> The primary 95% interval includes zero. The export lacks
          the daily market control needed to measure adjusted alpha. Fills and investability remain
          unverified.
        </p>
      </div>
      <details>
        <summary>Scope and limitations of the published export</summary>
        <ul>
          {data.limitations.map((line) => (
            <li key={line}>{line}</li>
          ))}
        </ul>
      </details>
    </section>
  )
}

function Workspace({ data, openPreview }: { data: Source; openPreview: () => void }) {
  const history = 'summary' in data ? data : null
  const [notes, toggle] = useState(false)
  const halted = data.audit.books.filter((b) => b.halt).length
  const stale = data.audit.books.filter((b) => b.stale_days > 0).length
  const [tab, show] = useState<Tab>('Performance')
  const [focus, choose] = useState<Strategy>('WG')
  const [setting, set] = useState<Setting>(reference)
  const change = (patch: Partial<Setting>) => set({ ...setting, ...patch })
  const current = data.scenario(setting)
  const props = { data, current, focus, choose, change }
  const fixed = tab === 'Confidence'
  function reset() {
    set(reference)
    choose('WG')
  }
  return (
    <div className={'simulation validation stack' + (history ? ' published' : '')}>
      <div className="row sim-config">
        <Segments items={tabs} value={tab} set={show} label="Validation view" />
        {fixed ? (
          <small>
            Reference only · Both policies · ATR · 09:20 IST · 20 bp per side · 0 bp slippage
          </small>
        ) : (
          <div className="settings" role="group" aria-label="Comparison settings">
            <Option
              label="Pairs"
              items={minima}
              value={setting.minimum}
              set={(minimum) => change({ minimum })}
              format={(n) => n + '/60'}
            />
            <Option
              label="Time IST"
              items={times}
              value={setting.execution}
              set={(execution) => change({ execution })}
            />
            <Option
              label="Fee / side"
              items={fees}
              value={setting.fee_bp}
              set={(fee_bp) => change({ fee_bp })}
              format={(n) => n + ' bp'}
            />
            <Option
              label="Slip / side"
              items={slips}
              value={setting.slippage_bp}
              set={(slippage_bp) => change({ slippage_bp })}
              format={(n) => n + ' bp'}
            />
            <button
              className="secondary icon"
              aria-label="Reset comparison"
              title="Reset to the primary setting"
              onClick={reset}
            >
              <RotateCcw />
            </button>
          </div>
        )}
      </div>
      {history ? (
        <div className="validation-context row">
          <span>
            <strong>
              {fixed
                ? 'Reference settings'
                : key(setting) === key(reference)
                  ? 'Primary setting'
                  : 'Sensitivity setting'}
            </strong>{' '}
            · ATR · Start 100 NAV · {halted} of {data.audit.books.length} halted · {stale} had missing
            closes
          </span>
          <span>
            W0 · Original baseline <i /> WG · Experimental challenger
            <button
              className="link"
              aria-expanded={notes}
              aria-controls="c5b-notes"
              onClick={() => toggle(!notes)}
            >
              <Info /> Why experimental?
            </button>
          </span>
        </div>
      ) : (
        !fixed && (
          <div className="validation-context row">
            <span>
              <strong>
                {key(setting) === key(reference) ? 'Primary setting' : 'Sensitivity setting'}
              </strong>{' '}
              · ATR · NAV starts at 100 · 8% closing halt
            </span>
            <span>
              W0 · Original baseline <i /> WG · Experimental challenger
            </span>
          </div>
        )
      )}
      {history && notes && <Limitations data={history} />}
      {tab === 'Performance' ? (
        <PerformanceReview {...props} risk={() => show('Drawdown & halt')} />
      ) : tab === 'Robustness' ? (
        <Robustness {...props} inspect={() => show('Performance')} />
      ) : tab === 'Drawdown & halt' ? (
        <RiskAndHalt {...props} />
      ) : tab === 'Confidence' ? (
        <Confidence data={data} />
      ) : (
        <Coverage {...props} />
      )}
      <div className="row references">
        {history ? (
          <>
            <span>C5B · 2022–2023 · Provisional simulation · Assumed fills · No proof of alpha</span>
            <button className="link" onClick={openPreview}>
              <FlaskConical /> Open synthetic preview
            </button>
          </>
        ) : (
          <>
            <span>Synthetic preview · Invented sessions only · C5B v1 layout</span>
            <span>Descriptive only · No inference of investability or a persistent advantage</span>
          </>
        )}
      </div>
    </div>
  )
}
