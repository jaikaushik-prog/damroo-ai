import { z } from 'zod'

// Profile of the full C2B v1 contract consumed by this viewer. Unknown fields
// are stripped, and compact summaries cannot satisfy the trace requirements.
import { armKeys, factors, ids, type Fee } from './keys.ts'
export * from './keys.ts'

const date = z.iso.date()
const source = z.literal('synthetic')
const count = z.int().nonnegative()
const fraction = z.number().min(0).max(1)
const net = z.number().min(-1).nullable()
const dd = z.number().min(-1).max(0).nullable()
const symbol = z.string().regex(/^[A-Z0-9&._-]{1,32}$/)
const names = z.array(symbol).refine((a) => a.length === new Set(a).size)
const money = z.string().regex(/^(0|[1-9]\d{0,10})\.\d{2}$/)
const signed = z.string().regex(/^-?(0|[1-9]\d{0,10})\.\d{2}$/)
const price = money.refine((x) => Number(x) > 0)
const columns = z.partialRecord(z.enum(['momentum', ...factors]), fraction)
const action = z.object({
  action: z.enum(['BUY', 'SELL', 'HOLD', 'STAY_OUT']),
  reason: symbol,
  id: symbol.nullable(),
  delta: z.int(),
})
const cohort = z.object({
  date,
  reason: symbol,
  selected: names,
  actions: z.array(action),
  ranking: z.array(z.object({ id: symbol, score: fraction, ranks: columns })),
  frozen: z.array(
    z.object({
      cohort_date: date,
      symbol,
      target: count,
      delta: z.int(),
      limit: price.nullable(),
      stop_distance: price.nullable(),
      priority: count,
    }),
  ),
})
const daily = z
  .object({
    date,
    cash: money,
    confirmed_nav: money.nullable(),
    nav: money,
    stale: z.boolean(),
    exposure: fraction.nullable(),
    drawdown: dd,
    net_return: net,
    actions: z.array(action),
    holdings: z.record(symbol, count),
    halted: z.boolean(),
  })
  .refine(
    (d) =>
      d.stale === (d.confirmed_nav === null) &&
      (!d.stale || (d.exposure === null && d.drawdown === null && d.net_return === null)),
  )
const event = z
  .object({
    action: z.enum(['BUY', 'SELL', 'DEFER', 'CANCEL', 'HALT', 'STAY_OUT']),
    instant: z.iso.datetime({ offset: true }).refine((s) => s.endsWith('+05:30')),
    reason: symbol,
    symbol: symbol.nullable(),
    quantity: count.nullable(),
    price: price.nullable(),
    charge: money.nullable(),
    cash: money,
    stops: z.record(symbol, price.nullable()),
    overshoot: money.optional(),
  })
  .refine(
    (e) =>
      !['BUY', 'SELL'].includes(e.action) ||
      (e.price && e.quantity && e.charge && e.symbol && (e.action === 'BUY' || e.overshoot != null)),
  )
const monthly = z
  .object({
    month: z.string().regex(/^\d{4}-(0[1-9]|1[0-2])$/),
    sessions: count,
    confirmed: z.boolean(),
    full: z.boolean(),
    net_return: net,
    pnl: signed.nullable(),
    target_met: z.boolean().nullable(),
  })
  .refine((m) => (m.target_met !== null) === (m.full && m.confirmed))
const summary = z
  .object({
    sessions: count,
    reconciled: z.literal(true),
    complete: z.boolean(),
    net_pnl: signed.nullable(),
    net_return: net,
    charges: money,
    turnover_inr: money,
    mean_confirmed_exposure: fraction.nullable(),
    worst_confirmed_drawdown: dd,
    event_counts: z.record(symbol, count),
    risk_breaches: count,
    target_hits: count,
    evaluated_months: count,
    stale_dates: z.array(date),
    ending_cash: money,
    ending_confirmed_nav: money.nullable(),
  })
  .refine(
    (s) =>
      s.complete === (s.net_pnl !== null && s.net_return !== null) &&
      s.target_hits <= s.evaluated_months,
  )
const book = z.object({
  summary,
  daily: z.array(daily).nonempty(),
  events: z.array(event),
  cohorts: z.array(cohort).nonempty(),
  monthly: z.array(monthly),
})
const block = z.object({ start: date, end: date })
const full = z.object({
  schema: z.literal('fortitude.c2b.report.v1'),
  source,
  block,
  config: z.object({
    fee_bps_per_side: z.union([z.literal(20), z.literal(40)]),
    initial_cash: z.literal('1000000.00'),
    same_open_proceeds: z.literal(false),
    halt_mode: z.literal('block'),
    arms: z.record(
      z.enum(armKeys),
      z.object({
        gate: z.enum(['f5', 'simple']).nullable(),
        screen: z.enum(['momentum', 'f1']).nullable(),
        weights: columns,
      }),
    ),
  }),
  panels: z
    .array(
      z.object({
        date,
        entry: date.nullable(),
        exit: date.nullable(),
        prior_count: count,
        mask: names,
        reason: symbol.nullable(),
        market_available: z.boolean(),
        f5: z.boolean().nullable(),
        simple: z.boolean().nullable(),
      }),
    )
    .nonempty(),
  arms: z.record(z.enum(armKeys), book),
  comparison: z.object({
    contrasts: z.record(
      z.string(),
      z.object({
        mean_net_bp: z.number().nullable(),
        paired_days: count,
      }),
    ),
  }),
  selection: z.object({
    basis: z.literal('hypothetical_gross_F_minus_B'),
    coverage: z.object({ measured: count, planned_non_cash: count, joint_complete: count }),
    rows: z.array(
      z.object({
        date,
        K: count,
        kept: names,
        added: names,
        displaced: names,
        D_over_K: z.number().nullable(),
        D_over_10: z.number().nullable(),
        per_changed_slot: z.number().nullable(),
        labels: z.record(symbol, net),
        joint_complete: z.boolean(),
      }),
    ),
  }),
})
export type Report = z.infer<typeof full>
export type Cohort = z.infer<typeof cohort>
export type Daily = z.infer<typeof daily>

export function requireValid(ok: unknown, message: string): asserts ok {
  if (!ok) throw Error(message)
}

export function parseReport(input: unknown, expected: Fee): Report {
  const r = full.parse(input)
  requireValid(r.config.fee_bps_per_side === expected, 'Unexpected fee in basis points')
  for (const key of armKeys) {
    const { daily, cohorts, summary, events } = r.arms[key]
    const { weights, gate, screen } = r.config.arms[key]
    requireValid(
      screen === (key === 'M' || key === 'MG' ? 'momentum' : key === 'O1' ? null : 'f1'),
      'Invalid screen',
    )
    if (summary.complete) {
      const pnl = Number(summary.net_pnl)
      requireValid(
        Math.abs(pnl / Number(r.config.initial_cash) - summary.net_return!) < 1e-10 &&
          Math.abs(pnl - (Number(summary.ending_confirmed_nav) - Number(r.config.initial_cash))) < 0.001,
        'Inconsistent INR or net return units',
      )
    }
    const fields =
      key === 'M' || key === 'MG'
        ? ['momentum']
        : key === 'B'
          ? ['f1']
          : factors.filter((_, i) => key !== 'O' + (i + 1))
    requireValid(
      Object.keys(weights).length === fields.length &&
        fields.every((k) => weights[k as keyof typeof weights] === 1 / fields.length),
      'Unexpected ranking weights',
    )
    requireValid(
      gate === (key === 'R' ? 'simple' : ['M', 'U', 'O5'].includes(key) ? null : 'f5'),
      'Unexpected gate',
    )
    requireValid(
      daily.length === summary.sessions &&
        daily[0].date === r.block.start &&
        daily.at(-1)?.date === r.block.end &&
        daily.every((d, i) => d.date === r.arms.F.daily[i]?.date && (!i || daily[i - 1].date < d.date)),
      'Unmatched daily calendars',
    )
    requireValid(
      summary.ending_cash === daily.at(-1)?.cash &&
        summary.ending_confirmed_nav === daily.at(-1)?.confirmed_nav,
      'Inconsistent closing balances',
    )
    requireValid(
      events.every(
        (e, i) =>
          e.instant.slice(0, 10) >= r.block.start &&
          e.instant.slice(0, 10) <= r.block.end &&
          (!i || e.instant >= events[i - 1].instant),
      ),
      'Invalid event clock',
    )
    // Reject percentages passed as fractions without reconstructing trades.
    for (const [i, d] of daily.entries()) {
      if (d.stale) continue
      const previous = i === 0 ? r.config.initial_cash : daily[i - 1].confirmed_nav
      if (previous !== null && Number(previous) > 0)
        requireValid(
          d.net_return !== null &&
            Math.abs(Number(d.confirmed_nav) / Number(previous) - 1 - d.net_return) < 1e-10,
          'Unexpected daily return unit',
        )
      if (Number(d.confirmed_nav) > 0)
        requireValid(
          d.exposure !== null &&
            Math.abs(1 - Number(d.cash) / Number(d.confirmed_nav) - d.exposure) < 1e-10,
          'Unexpected exposure unit',
        )
    }
    for (const e of events) {
      if (e.action !== 'BUY' && e.action !== 'SELL') continue
      const notional = e.quantity! * Number(e.price!.replace('.', ''))
      const scaled = notional * expected
      requireValid(
        Number.isSafeInteger(scaled + 5000) &&
          Math.floor((scaled + 5000) / 10000) === Number(e.charge!.replace('.', '')),
        'Inconsistent fill fee',
      )
    }
    requireValid(cohorts.length === r.panels.length, 'Missing cohort')
    for (const [i, c] of cohorts.entries()) {
      const p = r.panels[i]
      requireValid(
        p.date === c.date &&
          (!i || c.date > cohorts[i - 1].date) &&
          (!p.entry || p.entry > c.date) &&
          (!p.exit || (p.entry && p.exit > p.entry)) &&
          p.mask.length <= p.prior_count,
        'Invalid signal clock or mask',
      )
      requireValid(
        new Set(c.ranking.map((x) => x.id)).size === c.ranking.length &&
          c.ranking.every((x) => {
            if (!p.mask.includes(x.id) || !fields.every((k) => Object.hasOwn(x.ranks, k))) return false
            const average =
              fields.reduce((a, k) => a + x.ranks[k as keyof typeof weights]!, 0) / fields.length
            return Math.abs(average - x.score) < 1e-10
          }) &&
          c.selected.length <= 10 &&
          c.selected.every((id, j) => c.ranking[j]?.id === id) &&
          c.frozen.every((o) => o.cohort_date === c.date),
        'Invalid shortlist or order',
      )
    }
  }
  return r
}

const amount = z
  .union([z.number().multipleOf(0.01), z.string().regex(/^\d+(\.\d{1,2})?$/)])
  .transform(Number)
  .refine((x) => x > 0 && Number.isSafeInteger(Math.round(x * 100)))
export const scenario = z.object({
  source,
  schema: z.literal('fortitude.c2b.scenario.v1'),
  block,
  panels: z
    .array(
      z.object({
        date,
        f5: z.boolean(),
        simple: z.boolean(),
        stocks: z.array(
          z.object({
            id: symbol,
            momentum: z.number(),
            atr: amount,
            signal_close: amount,
            traded_value: amount,
          }),
        ),
      }),
    )
    .nonempty(),
})
export const labels = z.object({
  source,
  schema: z.literal('fortitude.dashboard.cases.v1'),
  cases: z.array(z.object({ id: z.enum(ids), title: z.string().min(1) })).length(3),
  illustration: z.object({
    session_offsets: z
      .array(z.int())
      .length(13)
      .refine((a) => a.every((v, i) => v === -60 + 5 * i)),
    paths: z.object({
      A: z.array(z.number().positive()).length(13),
      B: z.array(z.number().positive()).length(13),
    }),
  }),
})
