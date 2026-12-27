import type { Decision } from '../engine/views'
import { budget, rationale, stock, type Pick } from '../math/decision'
import { dateLabel, inr, num, signed } from '../math/format'
import { Row } from './base'

export function Memo({ data: d, pick }: { data: Decision; pick: Pick }) {
  const m = rationale(d)
  const order = d.order
  return (
    <section className="memo">
      <div>
        <span className="eyebrow">
          Signal close · {dateLabel(d.date, true)} · {d.fee} bp per side
        </span>
        <h3>{order ? 'BUY · Stock ' + m.selected : 'STAY OUT · Hold cash'}</h3>
        <p>
          Committee vote · <strong>{stock(pick)}</strong>. The strategy ranks {m.selected} ahead of{' '}
          {m.displaced} by {num(m.delta)} points.{' '}
          {order
            ? 'F5 admits the group for the next open.'
            : 'F5 vetoes the whole group. No order was frozen.'}
        </p>
        <Row label="Selected / displaced · pre-gate">
          {m.selected} / {m.displaced}
        </Row>
        <Row label={'Supports · ' + m.support.label} cls="amber">
          {signed(m.support.points)} pts
        </Row>
        <Row label={'Opposes · ' + m.opposition.label} cls="blue">
          {signed(m.opposition.points)} pts
        </Row>
      </div>
      <div>
        <Row label="Position · shares / limit">
          {order ? order.quantity + ' / ≤ ' + inr(order.limit) : 'No order'}
        </Row>
        <Row label="Stop distance">{order ? inr(order.distance) + ' below fill' : 'No stop'}</Row>
        <Row label="Planned risk budget">{inr(budget(d), 0)} · 0.5% NAV</Row>
        <Row label="Market gate · C2C preset">{d.reasons.F}</Row>
        <Row label="Synthetic inputs">{d.breadth} eligible · market present</Row>
        <small>
          Five-session horizon · {inr(d.initial, 0)} capital · 10% cap per name · 8% confirmed drawdown
          halt.
        </small>
      </div>
    </section>
  )
}
