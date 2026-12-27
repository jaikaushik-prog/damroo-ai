import { createRoot } from 'react-dom/client'
import { useRef, useState } from 'react'
import {
  Activity,
  ArrowLeftRight,
  BookOpen,
  ChartNoAxesCombined,
  Clock3,
  FlaskConical,
  LayoutDashboard,
  LockKeyhole,
  LockKeyholeOpen,
  RotateCcw,
  ShieldCheck,
} from 'lucide-react'
import { desk, reveal } from './engine/load'
import type { Result } from './engine/load'
import { ids } from './engine/keys'
import type { Id, Fee } from './engine/keys'
import { dateLabel } from './math/format'
import type { Example } from './math/paths'
import { Segments, Modal, Fees, Row } from './ui/base'
import { Terminal } from './screens/Terminal'
import { Compare } from './screens/Compare'
import { Inspector } from './screens/Inspector'
import { ResearchLab } from './screens/ResearchLab'
import { Risk } from './screens/Risk'
import './style.css'

const tabs = [
  ['Decision', LayoutDashboard],
  ['Compare', ArrowLeftRight],
  ['Paths', Activity],
  ['Research', ChartNoAxesCombined],
  ['Risk', ShieldCheck],
] as const
type Tab = (typeof tabs)[number][0]
export type Pick = 'A' | 'B' | 'Cash'
function App() {
  const [page, show] = useState<Tab>('Decision')
  const [id, caseId] = useState<Id>('01')
  const [fee, fees] = useState<Fee>(20)
  const [pick, choose] = useState<Pick | null>(null)
  const [receipt, open] = useState<Result | null>(null)
  const request = useRef(0)
  const [failed, fail] = useState(false)
  const [dialog, modal] = useState<'guide' | 'gate' | null>(null)
  const [example, setExample] = useState<Example>('Burst')
  const data = desk[id][fee]
  const result = pick && receipt?.id === id && receipt.fee === fee ? receipt : null
  function go(tab: Tab) {
    show(tab)
    window.scrollTo({ top: 0 })
  }
  function reset() {
    request.current++
    choose(null)
    open(null)
    fail(false)
  }
  function inspect(v: Example) {
    setExample(v)
    go('Paths')
  }
  const active = page === 'Decision' || page === 'Compare'
  return (
    <>
      <header>
        <div className="shell row">
          <button className="brand" onClick={() => go('Decision')}>
            <img alt="" src="./fortitude.svg" />
            FORTITUDE
          </button>
          <nav aria-label="Workspace">
            {tabs.map(([name, Icon]) => (
              <button
                key={name}
                aria-current={page === name ? 'page' : undefined}
                onClick={() => go(name)}
              >
                <Icon />
                {name}
              </button>
            ))}
          </nav>
          <div className="inline tools">
            <span className="badge">
              <FlaskConical /> Synthetic
            </span>
            <button className="secondary" onClick={() => modal('guide')} aria-label="Guide">
              <BookOpen />
              <span>Guide</span>
            </button>
            <button
              className="secondary icon"
              aria-label="Reset demo"
              title="Reset demo"
              onClick={() => {
                caseId('01')
                fees(20)
                reset()
                setExample('Burst')
                go('Decision')
              }}
            >
              <RotateCcw />
            </button>
          </div>
        </div>
      </header>
      <main className="shell">
        {active && (
          <div className="row controls">
            <div className="inline">
              <Segments
                label="Decision case"
                value={id}
                items={ids}
                set={(v) => {
                  if (id !== v) {
                    caseId(v)
                    reset()
                  }
                }}
                render={(v) => 'Case ' + v}
              />
              <span className="clock">
                <Clock3 /> {dateLabel(data.date, true)} · 15:30 IST
              </span>
            </div>
            <div className="inline">
              <Fees
                fee={fee}
                set={(v) => {
                  if (v !== fee) {
                    fees(v)
                    reset()
                  }
                }}
              />
              <span className="lock">
                {result ? <LockKeyholeOpen /> : <LockKeyhole />} {result ? 'Revealed' : 'Outcome hidden'}
              </span>
            </div>
          </div>
        )}
        {page === 'Decision' && (
          <Terminal
            key={id + fee}
            data={data}
            pick={pick}
            result={result}
            choose={(p) => {
              reset()
              choose(p)
            }}
            gate={() => modal('gate')}
            inspect={inspect}
            compare={() => go('Compare')}
            hide={() => open(null)}
            reveal={async () => {
              const key = ++request.current
              try {
                const value = await reveal(id, fee)
                if (key === request.current) {
                  open(value)
                  fail(false)
                }
              } catch {
                if (key === request.current) fail(true)
              }
            }}
            next={() => {
              caseId(ids[(ids.indexOf(id) + 1) % ids.length])
              reset()
              window.scrollTo({ top: 0 })
            }}
          />
        )}
        {page === 'Compare' && (
          <Compare
            key={id + fee}
            data={data}
            result={result}
            back={() => go('Decision')}
            inspect={inspect}
          />
        )}
        {page === 'Paths' && <Inspector initial={example} back={() => go('Decision')} />}
        {page === 'Research' && <ResearchLab />}
        {page === 'Risk' && <Risk />}
        {failed && active && (
          <p className="loss" role="alert">
            Execution unavailable. Regenerate the synthetic fixtures and rebuild.
          </p>
        )}
        <footer className="row">
          <span>Fortitude · Dumroo research desk</span>
          <span>Synthetic only · Historical evidence unavailable</span>
        </footer>
      </main>
      {dialog && (
        <Modal close={() => modal(null)} title={dialog === 'guide' ? 'Desk guide' : 'F5 · Entry gate'}>
          {dialog === 'guide' ? (
            <>
              <p>
                Choose A, B or cash on the Decision screen. Your choice opens the strategy’s frozen
                ticket. Reveal the receipt to see what happened in the Python simulation.
              </p>
              <p>
                <strong>Compare</strong> changes the weights in a local illustration.{' '}
                <strong>Paths</strong> walks through separate five-minute examples. Use the arrow keys on
                a chart to inspect a point.
              </p>
              <p>
                <strong>Research</strong> uses the longer C2B fixture. <strong>Risk</strong> has its own
                stress controls. These screens never change your case.
              </p>
              <p>
                All data are fictional. No historical imports, model estimates or live orders. One basis
                point (bp) is 0.01 percentage points. Amounts are in Indian rupees.
              </p>
            </>
          ) : (
            <>
              <p>
                One switch admits or blocks the entire new group after ranking. It leaves scores and
                existing exit obligations alone.
              </p>
              <Row label="Full strategy">{data.reasons.F}</Row>
              <Row label="Simple comparator">{data.reasons.R}</Row>
              <Row label="Ungated comparator">{data.reasons.U}</Row>
              <p>
                The simple comparator blocks when realised variance exceeds its prior 80th percentile and
                breadth falls below 40%. These switches are predetermined. Breadth, variance and a
                filtered HMM forecast are unavailable here. The research rule falls back to the simple
                gate when supported, otherwise it abstains. Missing current market evidence blocks new
                risk across all matched books.
              </p>
            </>
          )}
        </Modal>
      )}
    </>
  )
}
createRoot(document.getElementById('root')!).render(<App />)
