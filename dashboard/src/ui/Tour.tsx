import { Route } from 'lucide-react'
import type { Result } from '../engine/load'
import { inr } from '../math/format'

const times = ['0–9', '9–18', '18–27', '27–33', '33–44', '44–55', '55–62', '62–70', '70–83', '83–90']
export function TourCue({
  exit,
  stage,
  voted,
  result,
  omitted,
  followed,
}: {
  exit: () => void
  stage: number
  voted: boolean
  result: Result | null
  omitted: boolean
  followed: boolean
}) {
  function prompt() {
    switch (stage) {
      case 1:
        return voted
          ? 'Read the frozen ticket. Check the ranking before revealing execution.'
          : 'Vote for A, B or cash. The ranking and market gate stay sealed until you choose.'
      case 2:
        return omitted
          ? 'Compare A’s and B’s scores. Inspect the shock to see how relative strength can fade.'
          : 'Test without F2. Does the lead survive when one exceptional burst carries no penalty?'
      case 3:
        return followed
          ? 'Compare the two checkpoints. Which stock gave back more of its initial defence?'
          : 'After the shock, compare the first 15 minutes. Advance 30 minutes to test persistence.'
      case 4:
        return 'Move the sale below the stop. The independent stress test leaves the decision sealed.'
      case 5:
        return result
          ? 'Separate the stock’s result from the other nine positions. Next, vote on a fresh case.'
          : 'Reveal the simulated sale. How did the last position affect the whole portfolio?'
      case 6:
        if (!voted) return 'Vote again on a new case. Can the portfolio accept more risk?'
        if (!result)
          return 'The gate overrides the ranking. Reveal the book to compare it with ungated exposure.'
        return (
          'The book stayed in cash. ' +
          (Number(result.summary.U.net_pnl) > 0 ? 'Foregone gain' : 'Loss avoided') +
          ' versus ungated exposure was ' +
          inr(Math.abs(Number(result.summary.U.net_pnl))) +
          '.'
        )
      case 7:
        return 'Switch to development history. Does the four-factor ranking improve gross five-session selection?'
      case 8:
        return 'Now include costs and risk controls. Compare the halt dates and the time each book spent in cash.'
      case 9:
        return 'Separate losses already incurred from later opportunities. Compare drawdowns before judging the higher returns.'
      default:
        return 'Coverage and execution time can reverse the result. The historical evidence is inconclusive.'
    }
  }
  return (
    <div className="tour-cue" role="status" aria-atomic="true">
      <span className="tour-clock">{times[stage - 1]} s</span>
      <span>{prompt()}</span>
      <button className="link exit-tour" onClick={exit}>
        Exit tour
      </button>
      <span aria-hidden className="tour-progress">
        {times.map((v, i) => (
          <i key={v} className={i < stage ? 'done' : ''} />
        ))}
      </span>
    </div>
  )
}
export function TourGuide({ start }: { start: () => void }) {
  return (
    <>
      <p>
        Run a committee vote, inspect the evidence and test the strategy against development history.
        Start fresh at 20 bp per side. You control both reveals.
      </p>
      <button className="primary" onClick={start}>
        <Route />
        Start 90-second tour
      </button>
      <ol className="tour-list">
        <li>
          <span>0–33 s</span>
          <div>
            <strong>Make the call</strong>Vote for the last slot. Test the ranking, follow the shock and
            stress the stop.
          </div>
        </li>
        <li>
          <span>33–55 s</span>
          <div>
            <strong>Open the books</strong>Reveal the result. Choose Next vote, then compare a second
            decision.
          </div>
        </li>
        <li>
          <span>55–90 s</span>
          <div>
            <strong>Question the evidence</strong>Compare gross selection with simulated net results.
            Inspect the loss and halt tradeoff.
          </div>
        </li>
      </ol>
      <details className="tour-details">
        <summary>Navigation and data sources</summary>
        <p>
          Use the arrows at your own pace. The time ranges are rehearsal cues. Nothing advances
          automatically. Changing cases clears the vote. Your choice leaves the strategy’s orders fixed.
        </p>
        <p>
          Case, stress and research fees are independent. One basis point is 0.01 percentage points.
          History opens published development results. Reserved evaluation stays sealed.
        </p>
      </details>
    </>
  )
}
