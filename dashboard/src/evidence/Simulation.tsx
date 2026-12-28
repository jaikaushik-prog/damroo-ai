import { useState, useEffect, type ReactNode } from 'react'
import { AlertTriangle, RotateCcw } from 'lucide-react'
import { Head, Segments } from '../ui/base'
import { primary, fees, slips, sizes, minima, times, key } from './settings'
import type { Portfolio } from './portfolio'
import type { Setting, Tracked, Active } from './settings'
import { Performance } from './Performance'
import { Strategies, RiskReview, CostStress, Verdict } from './SimulationViews'
import { GroupWeighting } from './GroupWeighting'
import { LossReview } from './LossReview'

const tabs = [
  'Performance',
  'Why we lost',
  'Strategies',
  'Weighting',
  'Risk review',
  'Cost stress',
  'Verdict',
] as const
export type SimulationTab = (typeof tabs)[number]
export type SimulationNavigation = { tab: SimulationTab; show: (v: SimulationTab) => void }
let loaded: Portfolio | undefined

// This is the validated public file emitted at build time. A load error
// leaves the gross diagnostics and every synthetic case usable.
export function Simulation({ children, ...navigation }: SimulationNavigation & { children: ReactNode }) {
  const [data, store] = useState(loaded)
  const [failed, fail] = useState(false)
  useEffect(() => {
    if (loaded) return
    let active = true
    Promise.all([import('../../.generated/c3c.json?raw'), import('./portfolio')])
      .then(([module, { parseAggregate }]) => {
        if (!active) return
        loaded = parseAggregate(JSON.parse(module.default))
        store(loaded)
      })
      .catch(() => {
        if (active) fail(true)
      })
    return () => {
      active = false
    }
  }, [])
  const { tab } = navigation
  const allLost =
    data && [...data.scenarios.values()].every((s) => s.books.F.net_return < 0 && s.books.F.halt)
  return (
    <>
      <Head
        title={
          tab === 'Weighting'
            ? 'Why did the coverage rule change the result?'
            : tab === 'Verdict'
              ? 'Is there a reliable edge?'
              : tab === 'Why we lost'
                ? 'Why did we lose?'
                : 'How did the portfolio perform?'
        }
        sub={
          tab === 'Weighting' ? (
            <>
              <strong>Exploratory development results.</strong>{' '}
              {data && 'Group weighting gained at 60/60 and halted early at 58/60.'}
            </>
          ) : (
            <>
              {allLost && (
                <strong className="loss">
                  {tab === 'Verdict' ? 'No demonstrated edge. ' : ''}Baseline F lost money and halted in
                  every setting.{' '}
                </strong>
              )}
              As-stored prices and assumed fills.
            </>
          )
        }
      >
        {children}
      </Head>
      {failed ? (
        <p role="alert" className="panel pad loss">
          <AlertTriangle /> C3C simulation unavailable. The local aggregate is missing or incompatible
          with fortitude.c3c.aggregate.v1. Rebuild from the reviewed publication.
        </p>
      ) : !data ? (
        <p role="status" className="panel pad">
          Checking the published C3C books…
        </p>
      ) : (
        <Workspace data={data} {...navigation} />
      )}
    </>
  )
}

export function Option<T extends number | string>({
  label,
  items,
  value,
  set,
  format = String,
}: {
  label: string
  items: readonly T[]
  value: T
  set: (v: T) => void
  format?: (v: T) => string
}) {
  return (
    <label>
      {label}
      <select aria-label={label} value={value} onChange={(e) => set(items[e.target.selectedIndex])}>
        {items.map((x) => (
          <option key={x} value={x}>
            {format(x)}
          </option>
        ))}
      </select>
    </label>
  )
}
function Workspace({ data, tab, show }: { data: Portfolio } & SimulationNavigation) {
  const [setting, set] = useState<Setting>(primary)
  const [focus, choose] = useState<Tracked>('F')
  const [detail, inspect] = useState<Active>('F')
  const scenario = data.scenario(setting)
  function change(s: Partial<Setting>) {
    set({ ...setting, ...s })
  }
  function reset() {
    set(primary)
    choose('F')
    inspect('F')
  }
  return (
    <div className="simulation stack">
      <div className="row sim-config">
        <Segments items={tabs} label="Simulation view" value={tab} set={show} />
        {tab === 'Verdict' || tab === 'Why we lost' || tab === 'Weighting' ? (
          <small>
            {tab === 'Weighting'
              ? 'R4C / R4D'
              : tab === 'Verdict'
                ? 'Frozen comparisons'
                : 'R4A · Fixed comparison'}{' '}
            · ATR · 09:20 IST · 20 bp / side · 0 bp slippage
          </small>
        ) : (
          <div className="settings" role="group" aria-label="Published scenario">
            <Option
              label="Pairs"
              items={minima}
              value={setting.minimum}
              set={(minimum) => change({ minimum })}
              format={(v) => v + '/60'}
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
              format={(v) => v + ' bp'}
            />
            <Option
              label="Slip / side"
              items={slips}
              value={setting.slippage_bp}
              set={(slippage_bp) => change({ slippage_bp })}
              format={(v) => v + ' bp'}
            />
            <Option
              label="Sizing"
              items={sizes}
              value={setting.sizing}
              set={(sizing) => change({ sizing })}
            />
            <button
              className="secondary icon"
              onClick={reset}
              aria-label="Reset to primary setting"
              title="Reset to primary setting"
            >
              <RotateCcw />
            </button>
          </div>
        )}
      </div>
      {tab === 'Performance' ? (
        <Performance
          key={key(setting)}
          data={data}
          scenario={scenario}
          focus={focus}
          choose={choose}
          restore={() => change({ ...primary, minimum: setting.minimum })}
          risk={() => {
            inspect(focus)
            show('Risk review')
          }}
        />
      ) : tab === 'Why we lost' ? (
        <LossReview data={data} verdict={() => show('Verdict')} />
      ) : tab === 'Weighting' ? (
        <GroupWeighting />
      ) : tab === 'Strategies' ? (
        <Strategies
          scenario={scenario}
          data={data}
          inspect={(arm) => {
            inspect(arm)
            show('Risk review')
          }}
        />
      ) : tab === 'Risk review' ? (
        <RiskReview data={data} scenario={scenario} arm={detail} inspect={inspect} />
      ) : tab === 'Cost stress' ? (
        <CostStress
          data={data}
          scenario={scenario}
          choose={(s) => {
            set(s)
            choose('F')
            show('Performance')
          }}
        />
      ) : (
        <Verdict
          data={data}
          weighting={() => show('Weighting')}
          explore={(minimum) => {
            set({ ...primary, minimum })
            show('Strategies')
          }}
        />
      )}
      <div className="row references">
        <span>
          {tab === 'Weighting' ? 'R4C · 57e1407 · R4D · 3da2fa0 · ' : 'C3C · 51b166a · '}
          {tab === 'Why we lost' && 'R4A · 1b64b8d · '} {data.calendar.length.toLocaleString('en-IN')}{' '}
          live dates · Aug 2016 – Dec 2021 · NAV starts at {data.start}
        </span>
        <span>Provisional pool · Unverified adjustments, identity, liquidity and fills</span>
      </div>
    </div>
  )
}
