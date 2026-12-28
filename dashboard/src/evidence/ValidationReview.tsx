import { useEffect, useState, type ReactNode } from 'react'
import { ArrowRight, FlaskConical, LockKeyhole, RotateCcw } from 'lucide-react'
import { Head, Segments } from '../ui/base'
import { fees, slips, minima, times, key, type Setting } from './settings'
import { Option } from './Simulation'
import type { ValidationData } from './validation'
import { reference, type Strategy } from './validationSettings'
import { PerformanceReview, Robustness, RiskAndHalt, Confidence, Coverage } from './ValidationViews'

const tabs = ['Performance', 'Robustness', 'Drawdown & halt', 'Confidence', 'Coverage'] as const
type Tab = (typeof tabs)[number]

function Pending({ openPreview }: { openPreview: () => void }) {
  return (
    <section className="panel validation-pending">
      <div>
        <h2>Awaiting the reviewed aggregate</h2>
        <p>
          The single C5A run is complete. The C5B results await owner review. No validation returns are
          displayed here.
        </p>
        <div className="pending-sequence">
          <span>Run complete</span>
          <span>Review pending</span>
          <span>
            <LockKeyhole /> Evaluation sealed
          </span>
        </div>
        <button className="secondary" onClick={openPreview}>
          <FlaskConical /> Open synthetic preview <ArrowRight />
        </button>
        <p>Explore the interface with invented dates and values.</p>
      </div>
      <div>
        <h2>What would count as improvement?</h2>
        <p>
          WG needs a positive after-cost return and a lead over W0. The primary setting uses 60/60, ATR,
          09:20 IST, a 20 bp fee per side and no extra slippage.
        </p>
        <p>
          <strong>W0 · Original baseline</strong>Each of the four ranking factors gets one quarter.
        </p>
        <p>
          <strong>WG · Experimental challenger</strong>Shock defence and recovery share one third.
          Strength and durability each receive one third. F5 still controls entry.
        </p>
      </div>
    </section>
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
  const [data, store] = useState<ValidationData>()
  const [failed, fail] = useState(false)
  useEffect(() => {
    if (!preview || data) return
    let active = true
    Promise.all([import('../../.generated/validation-preview.json?raw'), import('./validation')])
      .then(([module, { parsePreview }]) => {
        if (active) store(parsePreview(JSON.parse(module.default)))
      })
      .catch(() => {
        if (active) fail(true)
      })
    return () => {
      active = false
    }
  }, [preview, data])
  return (
    <>
      <Head
        title={preview ? 'Did group weighting improve returns?' : 'What did validation show?'}
        sub={
          preview ? (
            <>
              <strong className="amber">Synthetic preview · 2001–2002.</strong> All dates and results
              here are invented.
            </>
          ) : (
            'January 2022 – December 2023 · Descriptive comparison · Separate from development.'
          )
        }
      >
        {children}
      </Head>
      {!preview ? (
        <Pending openPreview={openPreview} />
      ) : failed ? (
        <p role="alert" className="panel pad loss">
          Synthetic preview unavailable. The local fixture is missing or inconsistent. Regenerate the
          dashboard fixtures.
        </p>
      ) : data ? (
        <Workspace data={data} />
      ) : (
        <p role="status">Checking the synthetic fixture…</p>
      )}
    </>
  )
}

function Workspace({ data }: { data: ValidationData }) {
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
    <div className="simulation validation stack">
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
      {!fixed && (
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
      )}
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
        <span>Synthetic preview · Invented sessions only · C5B v1 layout</span>
        <span>Descriptive only · No inference of investability or a persistent advantage</span>
      </div>
    </div>
  )
}
