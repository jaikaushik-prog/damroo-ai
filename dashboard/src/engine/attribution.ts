import { requireValid, type Report } from './contract.ts'
import { paise, type Execution } from './views.ts'

// Only for the single-rebalance C2C fixtures. Audit the Python fills at projection
// time, without constructing orders or inferring an execution from a signal.
const books = ['M', 'B', 'F', 'U'] as const
type Book = (typeof books)[number]
function audit(report: Report, key: Book) {
  const { summary, events, daily, cohorts } = report.arms[key]
  requireValid(
    cohorts.length === 2 &&
      cohorts[1].reason === 'BLOCK_BOUNDARY' &&
      daily.length === 6 &&
      summary.complete &&
      summary.net_pnl !== null &&
      summary.ending_cash === summary.ending_confirmed_nav &&
      !Object.keys(daily.at(-1)!.holdings).length,
    'Expected a complete, closed case book',
  )
  const positions = new Map<string, { quantity: number; net: number; closed: boolean }>()
  let charges = 0
  let total = 0
  for (const fill of events) {
    const { symbol, quantity, price, charge, action } = fill
    requireValid(
      symbol &&
        quantity &&
        price &&
        charge &&
        (action === 'BUY' || action === 'SELL') &&
        cohorts[0].selected.includes(symbol),
      'Unexpected case event',
    )
    const previous = positions.get(symbol)
    requireValid(
      action === 'BUY' ? !previous : previous && !previous.closed && quantity === previous.quantity,
      'Unpaired case fill',
    )
    const flow = (action === 'BUY' ? -quantity : quantity) * paise(price) - paise(charge)
    total += flow
    charges += paise(charge)
    requireValid(
      Number.isSafeInteger(total) && total + paise(report.config.initial_cash) === paise(fill.cash),
      'Inconsistent case cash',
    )
    positions.set(symbol, { quantity, net: (previous?.net ?? 0) + flow, closed: action === 'SELL' })
  }
  requireValid(
    [...positions.values()].every((p) => p.closed) &&
      positions.size === (summary.event_counts.BUY ?? 0) &&
      positions.size === (summary.event_counts.SELL ?? 0) &&
      positions.size === cohorts[0].frozen.length &&
      paise(summary.net_pnl) === total &&
      paise(summary.charges) === charges,
    'Case totals do not reconcile',
  )
  const exposure = daily.map((d) => d.exposure).filter((x) => x !== null)
  if (summary.mean_confirmed_exposure !== null)
    requireValid(
      Math.abs(
        summary.mean_confirmed_exposure - exposure.reduce((sum, x) => sum + x, 0) / exposure.length,
      ) < 1e-10,
      'Inconsistent mean exposure',
    )
  return { total, positions }
}

export function attribution(report: Report, result: Execution) {
  requireValid(
    books.every(
      (key) =>
        result.summary[key].net_pnl === report.arms[key].summary.net_pnl &&
        result.summary[key].charges === report.arms[key].summary.charges,
    ),
    'Wrong comparison books',
  )
  const rows = books.map((key) => ({ key, ...audit(report, key) }))
  const full = rows.find((row) => row.key === 'F')!
  const ticket = full.positions.get('B')
  const alternative = rows.find((row) => row.key === 'B')!.positions.get('A')
  const other = [...full.positions].filter(([id]) => id !== 'B')
  const peers = other.reduce((sum, [, p]) => sum + p.net, 0)
  requireValid(
    (result.ticket
      ? ticket &&
        ticket.net === result.ticket.net &&
        ticket.quantity === result.ticket.buy.quantity &&
        other.length === result.choice.kept.length &&
        other.every(([id]) => result.choice.kept.includes(id))
      : full.positions.size === 0) && peers + (result.ticket?.net ?? 0) === full.total,
    'Ticket attribution mismatch',
  )
  const matched = rows.map(({ key, total }) => ({ key, total, increment: full.total - total }))
  return {
    full: full.total,
    peers,
    count: other.length,
    f1Ticket: alternative?.net ?? null,
    matched,
  }
}
export type Attribution = ReturnType<typeof attribution>
