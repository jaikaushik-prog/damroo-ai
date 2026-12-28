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
import { EvidenceScope, PeriodSelector, ValidationScope } from './evidence/Scope'
import { Review, CommitteePrint, type ReviewView } from './screens/Review'
import { Memo } from './ui/Memo'
import { stock, type Pick } from './math/decision'
import { Risk } from './screens/Risk'
import './style.css'
import './workflow.css'
import './evidence/evidence.css'
import './evidence/simulation.css'
import type { SimulationTab } from './evidence/Simulation'
import { TourCue, TourGuide } from './ui/Tour'
import './evidence/diagnostic.css'
import './tour.css'
import './polish.css'
import './evidence/validation.css'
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
const validationHash = '#validation'
const previewHash = '#validation-preview'
const evidenceHash = '#historical-evidence'
const simulationHash = '#portfolio-simulation'
const lossHash = '#why-we-lost'
const weightsHash = '#group-weighting'
function linkedTab(): SimulationTab {
  if (window.location.hash === weightsHash) return 'Weighting'
  return window.location.hash === lossHash ? 'Why we lost' : 'Performance'
}
const launchTour = window.location.hash === '#tour'
function linkedView(): ReviewView {
  if (window.location.hash === validationHash) return 'Validation'
  if (window.location.hash === previewHash) return 'Synthetic preview'
  if (linkedTab() !== 'Performance') return 'Portfolio Simulation'
  if (window.location.hash === simulationHash) return 'Portfolio Simulation'
  return window.location.hash === evidenceHash ? 'Historical Evidence' : 'Decision Attribution'
}
function App() {
  const [page, show] = useState<Tab>(linkedView() === 'Decision Attribution' ? 'Desk' : 'Review')
  const [section, setSection] = useState<ReviewView>(linkedView)
  const simulation = page === 'Review' && section === 'Portfolio Simulation'
  const preview = page === 'Review' && section === 'Synthetic preview'
  const validation = page === 'Review' && (section === 'Validation' || preview)
  const history = validation || simulation || (page === 'Review' && section === 'Historical Evidence')
  const [tour, startTour] = useState(launchTour)
  const [tab, showTab] = useState<SimulationTab>(linkedTab)
  const [omitted, omit] = useState(false)
  const [followed, follow] = useState(false)
  const previousVote = useRef<{ choice: Pick; receipt: Result } | null>(null)
  const why = simulation && tab === 'Why we lost'
  const weights = simulation && tab === 'Weighting'
  const verdict = simulation && tab === 'Verdict'
  const [guided, guide] = useState(true)
  const [id, caseId] = useState<Id>(launchTour ? '02' : '01')
  const [fee, fees] = useState<Fee>(20)
  const [labFee, labFees] = useState<Fee>(20)
  const [stressFee, stressFees] = useState<Fee>(20)
  const [pick, choose] = useState<Pick | null>(null)
  const [receipt, open] = useState<Result | null>(null)
  const request = useRef(0)
  const [failed, fail] = useState(false)
  const [dialog, modal] = useState<'guide' | 'gate' | 'memo' | null>(null)
  const [example, setExample] = useState<Example>(launchTour ? 'Shock' : 'Burst')
  const data = desk[id][fee]
  const result = pick && receipt?.id === id && receipt.fee === fee ? receipt : null
  const step = tabs.findIndex(([name]) => name === page)
  useEffect(() => {
    const url = new URL(window.location.href)
    if (validation) url.hash = preview ? previewHash : validationHash
    else if (history)
      url.hash = weights ? weightsHash : why ? lossHash : simulation ? simulationHash : evidenceHash
    else if (tour) url.hash = '#tour'
    else if (
      [
        evidenceHash,
        simulationHash,
        lossHash,
        weightsHash,
        validationHash,
        previewHash,
        '#tour',
      ].includes(url.hash)
    )
      url.hash = ''
    if (url.href !== window.location.href) window.history.replaceState(null, '', url)

    function followLink() {
      if (window.location.hash === '#tour') {
        beginTour()
        return
      }
      if (linkedView() !== 'Decision Attribution' || history) {
        startTour(false)
        showTab(linkedTab())
        modal(null)
        show('Review')
        reviewSection(linkedView())
      }
    }
    window.addEventListener('hashchange', followLink)
    return () => window.removeEventListener('hashchange', followLink)
  }, [history, simulation, why, weights, tour, validation, preview])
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
    previousVote.current = null
    omit(false)
    follow(false)
    showTab('Performance')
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
    showTab('Performance')
    show('Review')
    reviewSection(net ? 'Portfolio Simulation' : 'Historical Evidence')
  }
  function choosePeriod(view: 'Development' | 'Validation' | 'Synthetic preview') {
    startTour(false)
    if (view === 'Development') openHistory(true)
    else {
      show('Review')
      reviewSection(view)
    }
  }
  const blindTour = tour && !pick
  const forwardButton = useRef<HTMLButtonElement>(null)
  function vote(value: Pick | null) {
    select(value)
    if (tour && value) requestAnimationFrame(() => forwardButton.current?.focus({ preventScroll: true }))
  }
  const secondVote = tour && id === '03' && page === 'Desk'
  const reviewing = tour && page === 'Review' && section === 'Decision Attribution'
  const needsVote = tour && !pick && (page === 'Desk' || reviewing)
  const revealStep = (reviewing || secondVote) && pick && !result
  const testOmission = tour && page === 'Stocks' && !omitted
  const seeFollow = tour && page === 'Evidence' && !followed
  const stepNumber = history
    ? tour
      ? verdict
        ? 10
        : why
          ? 9
          : simulation
            ? 8
            : 7
      : simulation || validation
        ? 7
        : 6
    : secondVote
      ? 6
      : step + 1
  function openTab(next: SimulationTab) {
    if (next === 'Weighting') startTour(false)
    showTab(next)
    window.scrollTo({ top: 0 })
  }
  function previous() {
    if (validation) choosePeriod(preview ? 'Validation' : 'Development')
    else if (tour && verdict) openTab('Why we lost')
    else if (tour && why) openTab('Performance')
    else if (simulation) openHistory(false)
    else if (history) tour && id === '03' ? go('Desk') : reviewSection('Decision Attribution')
    else if (secondVote && previousVote.current) {
      const saved = previousVote.current
      hide()
      caseId('02')
      choose(saved.choice)
      fees(saved.receipt.fee)
      open(saved.receipt)
      go('Review')
    } else if (tour && page === 'Evidence' && followed) follow(false)
    else if (tour && page === 'Stocks' && omitted) omit(false)
    else if (step > 0) go(tabs[step - 1][0])
  }
  function advance() {
    if (tour && simulation && !verdict) openTab(why ? 'Verdict' : 'Why we lost')
    else if (testOmission) omit(true)
    else if (seeFollow) follow(true)
    else if (simulation || validation) {
      startTour(false)
      go('Desk')
    } else if (history) openHistory(true)
    else if (needsVote) go('Desk')
    else if (revealStep) void loadReceipt(fee)
    else if (reviewing && id === '02' && pick && result) {
      previousVote.current = { choice: pick, receipt: result }
      changeCase('03')
    } else if (page === 'Review' || secondVote) openHistory(false)
    else go(tabs[step + 1][0])
  }
  const forward =
    tour && simulation && !verdict
      ? why
        ? 'See verdict'
        : 'Explain loss'
      : testOmission
        ? 'Test without F2'
        : seeFollow
          ? 'Advance 30 min'
          : simulation || validation
            ? 'Return to desk'
            : history
              ? 'View portfolio'
              : needsVote
                ? page === 'Desk'
                  ? 'Vote below'
                  : 'Choose on desk'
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
                disabled={blindTour && name !== 'Desk'}
                onClick={() => {
                  if (tour && name !== page) startTour(false)
                  go(name)
                }}
              >
                <Icon />
                <span>{name}</span>
                <small>0{i + 1}</small>
              </button>
            ))}
          </nav>
          <div className="inline tools">
            {history ? (
              <PeriodSelector
                period={preview ? 'Synthetic preview' : validation ? 'Validation' : 'Development'}
                change={choosePeriod}
              />
            ) : (
              <span className="badge demo-source" aria-label="Synthetic demonstration">
                <FlaskConical /> Synthetic<span> demonstration</span>
              </span>
            )}
            {!tour && page === 'Desk' && (
              <button
                className="primary tour-entry"
                aria-label="Launch 90-second presentation"
                onClick={beginTour}
                title="Start a fresh 90-second tour"
              >
                <Route />
                90s<span> tour</span>
              </button>
            )}
            {!history && !blindTour && (
              <button
                className="secondary history-shortcut"
                onClick={() => {
                  startTour(false)
                  openHistory(true)
                }}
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
      <main className={tour ? 'shell on-tour' : 'shell'}>
        <div className={'row controls' + (history ? ' study-scope' : '')}>
          {history ? (
            validation ? (
              <ValidationScope preview={preview} change={choosePeriod} />
            ) : (
              <EvidenceScope simulation={simulation} change={openHistory} />
            )
          ) : (
            <>
              <div className="inline">
                {tour ? (
                  <span className="tour-case">Case {id} · Committee vote</span>
                ) : (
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
                )}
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
                  scope="Case"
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
              title={tour ? 'Exit tour' : 'Toggle guided mode'}
              aria-pressed={guided}
              onClick={() => {
                startTour(false)
                guide(!guided)
              }}
            >
              <Route />
              {guided
                ? (tour ? '90s · ' : 'Guided · ') +
                  String(stepNumber).padStart(2, '0') +
                  (tour ? '/10' : '/07')
                : 'Free navigation'}
            </button>
            {guided && (
              <>
                <button
                  className="secondary icon"
                  disabled={step === 0 && !secondVote}
                  aria-label="Previous step"
                  onClick={previous}
                >
                  <ArrowLeft />
                </button>
                <button
                  ref={forwardButton}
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
        {tour && (
          <TourCue
            exit={() => {
              startTour(false)
              guide(false)
            }}
            stage={stepNumber}
            voted={!!pick}
            result={history ? null : result}
            omitted={omitted}
            followed={followed}
          />
        )}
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
            blindTour={blindTour}
            choose={vote}
            gate={() => modal('gate')}
            inspect={(v) => {
              startTour(false)
              inspect(v)
            }}
            compare={() => go('Stocks')}
            review={() => go('Review')}
            hide={hide}
            reveal={unlock}
            next={() => {
              startTour(false)
              changeCase(ids[(ids.indexOf(id) + 1) % ids.length])
            }}
          />
        )}
        {page === 'Stocks' && (
          <Compare
            key={id + fee + (tour && omitted ? 'omit' : '')}
            initialOmission={tour && omitted}
            onOmission={tour ? omit : undefined}
            data={data}
            result={result}
            back={back}
            inspect={(v) => {
              startTour(false)
              inspect(v)
            }}
          />
        )}
        {page === 'Evidence' && (
          <Inspector
            key={tour ? String(followed) : 'default'}
            checkpoint={tour && example === 'Shock' ? (followed ? 'follow' : 'shock') : undefined}
            initial={example}
            back={back}
            onExample={(v) => {
              if (v !== 'Shock') startTour(false)
              setExample(v)
            }}
          />
        )}
        {page === 'Risk' && <Risk data={data} fee={stressFee} setFee={stressFees} />}
        {page === 'Review' && (
          <Review
            simulationTabs={{ tab, show: openTab }}
            section={section}
            change={(v) => {
              if (v !== section) startTour(false)
              reviewSection(v)
            }}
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
            {preview
              ? 'Synthetic preview · Invented data only · Reserved evaluation sealed'
              : validation
                ? 'C5B · Historical validation 2022–2023 · Reserved evaluation sealed'
                : weights
                  ? 'R4C / R4D · Exploratory development results · Reserved evaluation sealed'
                  : simulation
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
            <TourGuide start={beginTour} />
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
