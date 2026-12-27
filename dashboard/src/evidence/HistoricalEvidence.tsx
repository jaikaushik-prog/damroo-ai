import { useState } from 'react'
import { BookOpenText } from 'lucide-react'
import { Segments } from '../ui/base'
import { policies, intervals, study, type Policy, type Method } from './development'
import { Strategies, Factors } from './Estimates'
import { MarketGate, Coverage, Methodology } from './StudyDetails'

const sections = ['Strategy', 'Factor IC', 'Market gate', 'Coverage', 'Method'] as const

// There are deliberately no case, cash, fee or reveal props on this view.
export function HistoricalEvidence() {
  const [tab, show] = useState<(typeof sections)[number]>('Strategy')
  const [policy, setPolicy] = useState<Policy>('60/60')
  const [method, setMethod] = useState<Method>('HAC')
  const estimates = tab === 'Strategy' || tab === 'Factor IC'
  return (
    <div className="study">
      <div className="row study-controls">
        <Segments label="Development section" items={sections} value={tab} set={show} />
        {tab !== 'Method' && (
          <div className="inline study-options">
            {estimates && (
              <div className="inline">
                <small>95% interval</small>
                <Segments label="Interval method" items={intervals} value={method} set={setMethod} />
              </div>
            )}
            <div className="inline">
              <small>F1 pairs</small>
              <Segments
                label="F1 policy"
                items={policies}
                value={policy}
                set={setPolicy}
                render={(v) => v + (v === '60/60' ? ' Primary' : ' Sensitivity')}
              />
            </div>
          </div>
        )}
      </div>
      <div className="study-body" aria-live="polite">
        {tab === 'Strategy' ? (
          <Strategies policy={policy} method={method} />
        ) : tab === 'Factor IC' ? (
          <Factors policy={policy} method={method} />
        ) : tab === 'Market gate' ? (
          <MarketGate policy={policy} />
        ) : tab === 'Coverage' ? (
          <Coverage policy={policy} />
        ) : (
          <Methodology />
        )}
      </div>
      <div className="row references">
        <span>
          <BookOpenText /> Fortitude-R3B.md · r3b/evidence.md · Fortitude-C3B.md · {study.revision}
        </span>
        <span>2015–2021 · As-stored prices · Pre-gate diagnostics</span>
      </div>
    </div>
  )
}
