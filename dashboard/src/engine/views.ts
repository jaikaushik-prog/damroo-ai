import { armKeys, factors, requireValid, scenario } from './contract.ts'
import type { Arm, Report, Factor } from './contract.ts'

function mapArms<T>(fn: (key: Arm) => T) {
  return Object.fromEntries(armKeys.map((key) => [key, fn(key)])) as Record<Arm, T>
}

export function paise(value: string) {
  requireValid(/^-?(0|[1-9]\d{0,10})\.\d{2}$/.test(value), 'Expected INR with two decimals')
  return Number(value.replace('.', ''))
}

// No summaries, case titles, future prices, labels, events or post-close marks.
export function decision(rawScenario: unknown, report: Report) {
  const { panels, block } = scenario.parse(rawScenario)
  const signal = panels[0]
  const panel = report.panels[0]
  requireValid(
    signal.date === panel.date &&
      panel.f5 === signal.f5 &&
      panel.simple === signal.simple &&
      panel.entry === block.start &&
      panel.exit === block.end &&
      report.block.start === block.start &&
      report.block.end === block.end &&
      panel.market_available,
    'Mismatched scenario or signal',
  )
  const candidates = signal.stocks.filter((s) => s.id === 'A' || s.id === 'B')
  requireValid(
    candidates.length === 2 &&
      new Set(candidates.map((s) => s.id)).size === 2 &&
      candidates.every((s) => s.momentum === 0.12),
    'Expected two fractional 60-session returns',
  )
  const cohorts = mapArms((k) => report.arms[k].cohorts[0])
  const ranking = cohorts.F.ranking.map((row) => {
    const ranks = row.ranks as Record<Factor, number>
    requireValid(
      factors.every((k) => ranks[k] !== undefined),
      'Missing local percentile',
    )
    return { ...row, ranks }
  })
  const order = cohorts.F.frozen.find((o) => o.symbol === 'B')
  requireValid(
    cohorts.M.selected[9] === 'A' &&
      cohorts.B.selected[9] === 'A' &&
      cohorts.F.selected[9] === 'B' &&
      cohorts.O2.selected[9] === 'A' &&
      cohorts.B.selected.filter((x) => cohorts.F.selected.includes(x)).length === 9 &&
      ranking.some((x) => x.id === 'A') &&
      ranking.some((x) => x.id === 'B'),
    'Unexpected fixture selections',
  )
  requireValid(
    signal.f5
      ? cohorts.F.reason === 'ADMIT' &&
          order?.limit &&
          order.stop_distance &&
          order.delta > 0 &&
          cohorts.F.actions.some((a) => a.id === 'B' && a.action === 'BUY' && a.delta === order.delta)
      : cohorts.F.reason === 'F5_BLOCK' &&
          !cohorts.F.frozen.length &&
          cohorts.R.reason === 'SIMPLE_BLOCK',
    'Order inconsistent with gate',
  )
  return {
    source: report.source,
    date: panel.date,
    entry: panel.entry,
    exit: panel.exit,
    breadth: panel.mask.length,
    prior: panel.prior_count,
    gate: signal.f5,
    momentum: candidates[0].momentum,
    ranking,
    selections: mapArms((k) => cohorts[k].selected),
    reasons: mapArms((k) => cohorts[k].reason),
    weights: report.config.arms.F.weights as Record<Factor, number>,
    initial: report.config.initial_cash,
    fee: report.config.fee_bps_per_side,
    actions: cohorts.F.actions,
    order:
      order && order.limit && order.stop_distance
        ? { quantity: order.delta, limit: order.limit, distance: order.stop_distance }
        : null,
  }
}
export type Decision = ReturnType<typeof decision>

function receipt(report: Report, order: Decision['order']) {
  const events = report.arms.F.events.filter(
    (e) => e.symbol === 'B' && ['BUY', 'SELL'].includes(e.action),
  )
  if (!order) {
    requireValid(!events.length, 'Unexpected fills on veto')
    return null
  }
  if (!events.length) return null
  const [buy, sell] = events
  requireValid(
    events.length === 2 &&
      buy.action === 'BUY' &&
      sell.action === 'SELL' &&
      buy.quantity === order.quantity &&
      sell.quantity === buy.quantity &&
      buy.price &&
      sell.price &&
      buy.charge &&
      sell.charge &&
      buy.stops.B &&
      sell.overshoot &&
      buy.instant < sell.instant &&
      buy.instant.slice(0, 10) === report.panels[0].entry &&
      buy.instant.slice(11, 16) === '09:15' &&
      paise(buy.price) - paise(buy.stops.B) === paise(order.distance) &&
      paise(buy.price) <= paise(order.limit),
    'Unmatched execution',
  )
  const gross = buy.quantity * (paise(sell.price) - paise(buy.price))
  const costs = paise(buy.charge) + paise(sell.charge)
  requireValid(Number.isSafeInteger(gross) && Number.isSafeInteger(gross - costs), 'Unsafe ticket size')
  return { buy, sell, stop: buy.stops.B, gross, costs, net: gross - costs, overshoot: sell.overshoot }
}

export function execution(report: Report, snapshot: Decision) {
  const choice = report.selection.rows.find((c) => c.date === snapshot.date)
  requireValid(
    choice &&
      choice.added[0] === 'B' &&
      choice.displaced[0] === 'A' &&
      choice.K === snapshot.selections.F.length &&
      choice.added.length === 1 &&
      choice.displaced.length === 1 &&
      Object.hasOwn(choice.labels, 'A') &&
      Object.hasOwn(choice.labels, 'B') &&
      report.config.fee_bps_per_side === snapshot.fee,
    'Missing or mismatched choice attribution',
  )
  return {
    source: report.source,
    date: snapshot.date,
    choice,
    ticket: receipt(report, snapshot.order),
    days: report.arms.F.daily,
    summary: mapArms((k) => report.arms[k].summary),
  }
}
export type Execution = ReturnType<typeof execution>

export function research(report: Report) {
  const { arms, source, panels, selection, comparison } = report
  return {
    source,
    coverage: selection.coverage,
    fee: report.config.fee_bps_per_side,
    contrasts: comparison.contrasts,
    panels: panels.map((p) => ({
      date: p.date,
      prior: p.prior_count,
      eligible: p.mask.length,
      reason: p.reason,
      f5: p.f5,
    })),
    arms: mapArms((k) => ({
      summary: arms[k].summary,
      months: arms[k].monthly,
      days: arms[k].daily.map(({ date, confirmed_nav, drawdown }) => ({
        date,
        confirmed_nav,
        drawdown,
      })),
    })),
  }
}
export type Research = ReturnType<typeof research>
