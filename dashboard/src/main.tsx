import { createRoot } from 'react-dom/client'
import { useEffect, useRef, useState } from 'react'
import {
  Activity,
  Database,
  ArrowLeft,
  ArrowRight,
  FileText,
  Printer,
  Route,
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
import { dateLabel, inr } from './math/format'
import type { Example } from './math/paths'
import { Segments, Modal, Fees, Row } from './ui/base'
import { Terminal } from './screens/Terminal'
import { Compare } from './screens/Compare'
import { Inspector } from './screens/Inspector'
import { EvidenceScope } from './evidence/Scope'
import { Review, CommitteePrint, type ReviewView } from './screens/Review'
import { Memo } from './ui/Memo'
import { stock, type Pick } from './math/decision'
import { Risk } from './screens/Risk'
import './style.css'
import './workflow.css'
import './evidence/evidence.css'
import './evidence/simulation.css'
import './print.css'

const tabs = [
  ['Desk', LayoutDashboard, 'Portfolio Desk', 'Check ranking'],
  ['Stocks', ArrowLeftRight, 'Stock Intelligence', 'Inspect paths'],
  ['Evidence', Activity, 'Intraday Evidence', 'Assess risk'],
  ['Risk', ShieldCheck, 'Risk Management', 'Review decision'],
  ['Review', ChartNoAxesCombined, 'Decision Review', 'Check history'],
] as const
type Tab = (typeof tabs)[number][0]
// A link can open public evidence directly. No case or receipt is encoded in it.
const evidenceHash = '#historical-evidence'
const simulationHash = '#portfolio-simulation'
function linkedView(): ReviewView {
  if (window.location.hash === simulationHash) return 'Portfolio Simulation'
  return window.location.hash === evidenceHash ? 'Historical Evidence' : 'Decision Attribution'
}
function App() {
  const [page, show] = useState<Tab>(linkedView() === 'Decision Attribution' ? 'Desk' : 'Review')
  const [section, setSection] = useState<ReviewView>(linkedView)
  const simulation = page === 'Review' && section === 'Portfolio Simulation'
  const history = simulation || (page === 'Review' && section === 'Historical Evidence')
  const [tour, startTour] = useState(false)
  const [guided, guide] = useState(true)
  const [id, caseId] = useState<Id>('01')
  const [fee, fees] = useState<Fee>(20)
  const [labFee, labFees] = useState<Fee>(20)
  const [stressFee, stressFees] = useState<Fee>(20)
  const [pick, choose] = useState<Pick | null>(null)
  const [receipt, open] = useState<Result | null>(null)
  const request = useRef(0)
  const [failed, fail] = useState(false)
  const [dialog, modal] = useState<'guide' | 'gate' | 'memo' | null>(null)
  const [example, setExample] = useState<Example>('Burst')
  const data = desk[id][fee]
  const result = pick && receipt?.id === id && receipt.fee === fee ? receipt : null
  const step = tabs.findIndex(([name]) => name === page)
  useEffect(() => {
    const url = new URL(window.location.href)
    if (history) url.hash = simulation ? simulationHash : evidenceHash
    else if (url.hash === evidenceHash || url.hash === simulationHash) url.hash = ''
    if (url.href !== window.location.href) window.history.replaceState(null, '', url)

    function followLink() {
      if (linkedView() !== 'Decision Attribution' || history) {
        modal(null)
        show('Review')
        reviewSection(linkedView())
      }
    }
    window.addEventListener('hashchange', followLink)
    return () => window.removeEventListener('hashchange', followLink)
  }, [history, simulation])
  function reviewSection(view: ReviewView) {
    setSection(view)
    window.scrollTo({ top: 0 })
  }
  function go(tab: Tab) {
    setSection('Decision Attribution')
    show(tab)
    window.scrollTo({ top: 0 })
  }
  function hide() {
    request.current++
    open(null)
    fail(false)
  }
  function select(p: Pick | null) {
    hide()
    choose(p)
  }
  function changeCase(v: Id) {
    caseId(v)
    select(null)
    go('Desk')
  }
  function reset() {
    startTour(false)
    changeCase('01')
    fees(20)
    labFees(20)
    stressFees(20)
    guide(true)
    setExample('Burst')
  }
  async function loadReceipt(cost: Fee) {
    if (!pick) return
    const key = ++request.current
    try {
      const value = await reveal(id, cost)
      if (key === request.current) {
        open(value)
        fail(false)
      }
    } catch {
      if (key === request.current) fail(true)
    }
  }
  function inspect(v: Example) {
    setExample(v)
    go('Evidence')
  }
  function beginTour() {
    modal(null)
    reset()
    changeCase('02')
    setExample('Shock')
    startTour(true)
  }
  function openHistory(net: boolean) {
    show('Review')
    reviewSection(net ? 'Portfolio Simulation' : 'Historical Evidence')
  }
  const secondVote = tour && id === '03' && page === 'Desk'
  const reviewing = tour && page === 'Review' && section === 'Decision Attribution'
  const needsVote = tour && !pick && (page === 'Desk' || reviewing)
  const revealStep = (reviewing || secondVote) && pick && !result
  const stepNumber = history ? (simulation ? 7 : 6) + (tour ? 1 : 0) : secondVote ? 6 : step + 1
  function advance() {
    if (simulation) {
      startTour(false)
      go('Desk')
    } else if (history) openHistory(true)
    else if (needsVote) go('Desk')
    else if (revealStep) void loadReceipt(fee)
    else if (reviewing && id === '02') changeCase('03')
    else if (page === 'Review' || secondVote) openHistory(false)
    else go(tabs[step + 1][0])
  }
  const forward = simulation
    ? 'Return to desk'
    : history
      ? 'View portfolio'
      : needsVote
        ? 'Choose on desk'
        : revealStep
          ? 'Reveal result'
          : reviewing && id === '02'
            ? 'Next vote'
            : secondVote
              ? 'Check history'
              : tabs[step][3]
  const back = () => go('Desk')
  const unlock = () => loadReceipt(fee)
  const memo = () => modal('memo')
  return (
    <>
      <header>
        <div className="shell row">
          <button className="brand" onClick={back}>
            <img alt="" src="./fortitude.svg" />
            <span>
              FORTITUDE<small>Portfolio Intelligence</small>
            </span>
          </button>
          <nav aria-label="Workspace">
            {tabs.map(([name, Icon, title], i) => (
              <button
                key={name}
                aria-label={title}
                title={title}
                aria-current={page === name ? 'page' : undefined}
                onClick={() => go(name)}
              >
                <Icon />
                <span>{name}</span>
                <small>0{i + 1}</small>
              </button>
            ))}
          </nav>
          <div className="inline tools">
            {history ? (
              <span className="badge historical">
                <Database /> {simulation ? 'Simulation' : 'Development'}
              </span>
            ) : (
              <span className="badge demo-source" aria-label="Synthetic demonstration">
                <FlaskConical /> Synthetic<span> demonstration</span>
              </span>
            )}
            {!history && (
              <button
                className="secondary history-shortcut"
                onClick={() => openHistory(true)}
                title="Open historical portfolio"
                aria-label="Open historical portfolio"
              >
                <Database />
                <span>History</span>
              </button>
            )}
            <button className="secondary" onClick={() => modal('guide')} aria-label="Guide">
              <BookOpen />
              <span>Guide</span>
            </button>
            <button
              className="secondary icon"
              aria-label="Reset demo"
              title="Reset demo"
              onClick={reset}
            >
              <RotateCcw />
            </button>
          </div>
        </div>
      </header>
      <main className="shell">
        <div className={'row controls' + (history ? ' study-scope' : '')}>
          {history ? (
            <EvidenceScope simulation={simulation} change={openHistory} />
          ) : (
            <>
              <div className="inline">
                <Segments
                  label="Decision case"
                  value={id}
                  items={ids}
                  set={(v) => {
                    if (v !== id) {
                      startTour(false)
                      changeCase(v)
                    }
                  }}
                  render={(v) => 'Case ' + v}
                />
                <span className="clock">
                  <Clock3 /> {dateLabel(data.date, true)} · 15:30 IST
                </span>
              </div>
              <div className="inline context">
                <span className="mono">{inr(data.initial, 0)}</span>
                {pick ? (
                  <button className="link" onClick={memo} aria-label="Open investment memo">
                    <FileText /> {stock(pick)} · Memo
                  </button>
                ) : (
                  <span className="muted">Pick pending</span>
                )}
                <Fees
                  fee={fee}
                  set={(v) => {
                    if (v === fee) return
                    hide()
                    fees(v)
                    if (result) void loadReceipt(v)
                  }}
                />
                <span className="lock">
                  {result ? <LockKeyholeOpen /> : <LockKeyhole />}{' '}
                  {result ? 'Revealed' : 'Outcome hidden'}
                </span>
              </div>
            </>
          )}
          <div className="inline journey">
            <button
              className="link"
              aria-label="Guided mode"
              title="Toggle guided mode"
              aria-pressed={guided}
              onClick={() => {
                startTour(false)
                guide(!guided)
              }}
            >
              <Route />
              {guided
                ? (tour ? '90s · 0' : 'Guided · 0') + stepNumber + (tour ? '/08' : '/07')
                : 'Free navigation'}
            </button>
            {guided && (
              <>
                <button
                  className="secondary icon"
                  disabled={step === 0}
                  aria-label="Previous step"
                  onClick={() =>
                    simulation
                      ? openHistory(false)
                      : history
                        ? tour && id === '03'
                          ? go('Desk')
                          : reviewSection('Decision Attribution')
                        : go(tabs[step - 1][0])
                  }
                >
                  <ArrowLeft />
                </button>
                <button
                  className="secondary forward"
                  onClick={advance}
                  disabled={needsVote && page === 'Desk'}
                >
                  {forward} <ArrowRight />
                </button>
              </>
            )}
          </div>
        </div>
        {failed && !history && (
          <p className="loss" role="alert">
            Execution unavailable. Regenerate the synthetic fixtures and rebuild.
          </p>
        )}
        {page === 'Desk' && (
          <Terminal
            key={id + fee}
            data={data}
            pick={pick}
            result={result}
            choose={select}
            gate={() => modal('gate')}
            inspect={inspect}
            compare={() => go('Stocks')}
            review={() => go('Review')}
            hide={hide}
            reveal={unlock}
            next={() => changeCase(ids[(ids.indexOf(id) + 1) % ids.length])}
          />
        )}
        {page === 'Stocks' && (
          <Compare key={id + fee} data={data} result={result} back={back} inspect={inspect} />
        )}
        {page === 'Evidence' && <Inspector initial={example} back={back} onExample={setExample} />}
        {page === 'Risk' && <Risk data={data} fee={stressFee} setFee={stressFees} />}
        {page === 'Review' && (
          <Review
            section={section}
            change={reviewSection}
            data={data}
            pick={pick}
            result={result}
            reveal={unlock}
            hide={hide}
            back={back}
            labFee={labFee}
            labFees={labFees}
          />
        )}
        <footer className="row">
          <span>Fortitude · Portfolio Intelligence</span>
          <span>
            {simulation
              ? 'C3C · Exploratory historical portfolio simulation · Reserved evaluation sealed'
              : history
                ? 'R3B · Gross price comparisons only · No verified execution'
                : 'Synthetic demonstration · Historical results in Review'}
          </span>
        </footer>
      </main>
      {pick && !history && <CommitteePrint id={id} data={data} pick={pick} result={result} />}
      {dialog && (
        <Modal
          close={() => modal(null)}
          title={
            dialog === 'memo'
              ? 'Investment Decision Memo'
              : dialog === 'guide'
                ? 'Portfolio workflow'
                : 'F5 · Entry gate'
          }
        >
          {dialog === 'memo' && pick ? (
            <>
              <Memo data={data} pick={pick} />
              <div className="row print-tools">
                <small>
                  {result
                    ? 'Includes revealed fills and matched books.'
                    : 'Signal only · Execution stays hidden.'}
                </small>
                <button className="primary" onClick={() => window.print()}>
                  <Printer /> Print memo
                </button>
              </div>
            </>
          ) : dialog === 'guide' ? (
            <>
              <p>
                Follow two committee votes and test the strategy against historical evidence. The tour
                resets the demo at 20 bp. You control each reveal.
              </p>
              <button className="primary" onClick={beginTour}>
                <Route />
                Start 90-second tour
              </button>
              <p>
                <strong>0–35 s</strong> · Vote for B in Case 02. Try Omit F2 and follow the shock through
                the next 30 minutes. Test the gap on Risk.
              </p>
              <p>
                <strong>35–60 s</strong> · Reveal the book in Review. Select Next vote, choose B again
                and reveal what the gate did.
              </p>
              <p>
                <strong>60–90 s</strong> · Check history for the gross selection test. Choose View
                portfolio for the net simulation, inspect the halt and finish on Verdict.
              </p>
              <details className="tour-details">
                <summary>Navigation and data sources</summary>
                <p>
                  Use the top navigation freely or follow the arrows. Changing the case clears the vote.
                  The memo compares your choice with the strategy’s fixed orders.
                </p>
                <p>
                  The case, stress sandbox and research lab have separate fees. One basis point is 0.01
                  percentage points. Open History for the published simulation and gross diagnostics. The
                  reserved evaluation stays sealed.
                </p>
              </details>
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
