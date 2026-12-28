import { z } from 'zod'
import { key, exported, times, type Setting } from './settings.ts'

import { arms, pairs, type Strategy } from './validationSettings.ts'

// Keep runtime validation compatible with the offline viewer’s CSP.
if (typeof window !== 'undefined') z.config({ jitless: true })

const n = z.number()
const count = z.int().nonnegative()
const rate = n.min(-1).nullable()
const fraction = n.min(0).max(1).nullable()
const series = z.array(n.nullable())
const config = {
  minimum: z.literal([60, 58]),
  execution: z.enum(times),
  fee_bp: z.literal([20, 40]),
  slippage_bp: z.literal([0, 5, 10]),
}
const book = z.object({
  ...config,
  sizing: z.literal('ATR'),
  arm: z.enum(arms),
  end_nav: n.positive().nullable(),
  net_return: rate,
  gross: n.nullable(),
  sharpe: n.nullable(),
  max_drawdown: n.min(-1).max(0).nullable(),
  turnover: n.nonnegative(),
  mean_exposure: fraction,
  fees: n.nonnegative(),
  slippage: n.nonnegative(),
  daily_pairs: count,
  halt: z.iso.date().nullable(),
  stale_days: count,
  invested_cohorts: count,
  unresolved: count,
  buys: count,
  status: z.enum(['complete', 'partial_marks', 'unresolved']),
  measured_months: count,
  missing_months: count,
  positive_months: count,
  flat_months: count,
  negative_months: count,
  target_months: count,
  monthly_return: z.array(rate).length(24),
  monthly_pnl: series.length(24),
  nav: z.never().optional(),
  stop_overruns: count.optional(),
  loss_breaches: count.optional(),
  blocked_exit_days: count.optional(),
  stop: count.optional(),
  sells: count.optional(),
  stop_shortfall: n.nullable().optional(),
  halt_skip: count.optional(),
})
const gateCounts = z.strictObject({
  ADMIT: count,
  DISCRETIONARY_BLOCK: count,
  MISSING_CURRENT_MARKET: count,
  INSUFFICIENT_HISTORY: count,
})
const coverage = z.object({
  in_bounds_signals: count,
  panels: count,
  in_bounds: count,
  gates: gateCounts,
  wg_slots: count,
  added: count,
  changed_sets: count,
  reordered_only: count,
  matched: z.record(z.enum(times), z.object({ complete: count, missing: count })),
})

const bounds = z.object({
  se_bp: n.nonnegative().optional(),
  status: z.enum(['available', 'unavailable']),
  ci95_bp: z.tuple([n, n]).nullable(),
})
const daily = z.object({
  possible: count,
  usable: count,
  nonzero: count,
  mean_bp: n.nullable(),
  hac: z.object({ '5': bounds, '20': bounds, '40': bounds }),
  bootstrap: bounds.extend({ valid: count, attempted: count }),
})

const halt = z.object({
  trigger: z.iso.date().nullable(),
  first: z.enum(['left', 'right', 'neither', 'tied']),
  through_pp: n.nullable(),
  after_pp: n.nullable(),
  later_sessions: count.nullable(),
})
const absentDaily = z.strictObject({
  status: z.literal('unavailable'),
  reason: z.literal('no_daily_paths'),
})
const comparison = z.object({
  ...config,
  pair: z.enum(pairs),
  left_pct: n.nullable(),
  right_pct: n.nullable(),
  lift_pp: n.nullable(),
  profitable_improvement: z.boolean().nullable(),
  status: z.enum(['descriptive', 'provisional', 'unavailable']),
  daily: z.unknown(),
  halt,
})

// Both readers check their own source envelope before indexing the same named tables.
export const report = z.object({
  schema: z.literal('fortitude.c5b.validation.v1'),
  timezone: z.literal('IST'),
  protocol: z.literal('R5A'),
  interpretation: z.literal('descriptive'),
  starting_nav: z.literal(100),
  coefficients: z.strictObject({
    W0: z.tuple([z.literal(1), z.literal(1), z.literal(1), z.literal(1)]),
    WG: z.tuple([z.literal(2), z.literal(2), z.literal(1), z.literal(1)]),
  }),
  primary: z.strictObject({
    minimum: z.literal(60),
    execution: z.literal('09:20'),
    fee_bp: z.literal(20),
    slippage_bp: z.literal(0),
    pair: z.literal('WG-W0'),
    sizing: z.literal('ATR'),
  }),
  units: z.strictObject({
    rates: z.literal('fraction'),
    turnover: z.literal('two-sided notional / starting NAV'),
    amounts: z.literal('NAV units'),
    bp: z.literal('basis points'),
    pp: z.literal('percentage points'),
    pct: z.literal('percent'),
    clock: z.literal('IST'),
    costs: z.literal('per executed side'),
  }),
  sessions: count.min(2),
  scheduled: count,
  rejected_boundary: count,
  in_bounds: count,
  max_opening_opportunities: count,
  calendar_counts: z.object({ target_sessions: count, target_unobserved_count: count }),
  months: z.array(z.string()).length(24),
  books: z.array(book).length(120),
  comparisons: z.array(comparison).length(120),
  coverage: z.strictObject({ '60': coverage, '58': coverage }),
  uncertainty: z.object({
    lags: z.tuple([z.literal(5), z.literal(20), z.literal(40)]),
    primary_lag: z.literal(20),
    level: z.literal(0.95),
    measure: z.literal('paired daily mean difference in bp'),
  }),
  bootstrap: z.object({ seed: z.literal(17), draws: z.literal(2000), block_sessions: z.literal(20) }),
  primary_nav: z.never().optional(),
  calendar: z.never().optional(),
})
const preview = report.extend({
  evidence: z.literal('synthetic'),
  block: z.literal('alpha'),
  period: z.tuple([z.literal('2001-01-01'), z.literal('2002-12-31')]),
})
export type ResultBook = z.infer<typeof book>
export type SettingResult = {
  setting: Setting
  books: Record<Strategy, ResultBook>
  lift: number | null
  momentumLift: number | null
  profitableImprovement: boolean | null
  split: z.infer<typeof halt>
  status: z.infer<typeof comparison>['status']
}
export type ValidationData = ReturnType<typeof indexTables>
function check(ok: unknown, label: string): asserts ok {
  if (!ok) throw Error('Validation dashboard · ' + label)
}
function same(a: number | null, b: number | null, tol = 2.1e-9) {
  return a === null || b === null ? a === b : Math.abs(a - b) <= tol
}
function validateInterval(value: unknown, sessions: number) {
  const d = daily.parse(value)
  check(
    d.possible === sessions - 1 &&
      d.usable <= d.possible &&
      d.nonzero <= d.usable &&
      d.usable > 0 === (d.mean_bp !== null),
    'Paired session counts',
  )
  check(
    d.bootstrap.valid <= d.bootstrap.attempted && d.bootstrap.attempted === (d.usable < 20 ? 0 : 2000),
    'Bootstrap support',
  )
  for (const r of [...Object.values(d.hac), d.bootstrap]) {
    const ci = r.ci95_bp
    check((ci !== null) === (r.status === 'available'), 'Interval status')
    if (ci)
      check(
        ci[0] <= ci[1] && d.usable >= 20 && (r !== d.bootstrap || d.bootstrap.valid >= 1900),
        'Insufficient interval support',
      )
  }
  for (const h of Object.values(d.hac)) {
    if (h.ci95_bp)
      check(
        h.se_bp !== undefined &&
          d.mean_bp !== null &&
          same(h.ci95_bp[0], d.mean_bp - 1.96 * h.se_bp) &&
          same(h.ci95_bp[1], d.mean_bp + 1.96 * h.se_bp),
        'HAC interval mismatch',
      )
  }
  return d
}

function checkBook(b: ResultBook, doc: z.infer<typeof report>) {
  const monthly = b.monthly_return,
    pnl = b.monthly_pnl
  const valid = monthly.filter((v) => v !== null)
  check(
    b.measured_months === valid.length &&
      b.missing_months === monthly.length - valid.length &&
      b.positive_months === valid.filter((v) => v > 0).length &&
      b.negative_months === valid.filter((v) => v < 0).length &&
      b.flat_months === valid.filter((v) => v === 0).length &&
      b.target_months === valid.filter((v) => v >= 0.01).length &&
      monthly.every((r, i) => (r === null) === (pnl[i] === null)),
    'Month support',
  )
  check(
    b.stale_days <= doc.sessions &&
      b.daily_pairs < doc.sessions &&
      b.invested_cohorts <= doc.coverage[b.minimum].in_bounds &&
      (!b.halt || doc.months.includes(b.halt.slice(0, 7))) &&
      (b.status === 'unresolved') === b.unresolved > 0,
    'Book support',
  )
  if (b.status === 'unresolved') {
    check(b.net_return === null && b.gross === null, 'Unresolved return')
    return
  }
  check(
    (b.status === 'partial_marks') === b.stale_days > 0 && (b.stale_days > 0 || b.missing_months === 0),
    'Stale count',
  )
  check(
    b.net_return !== null &&
      b.end_nav !== null &&
      b.gross !== null &&
      same(b.end_nav - 100, b.net_return * 100, 5.2e-8) &&
      same(b.end_nav - 100, b.gross - b.fees - b.slippage),
    'NAV, return or cost units',
  )
  if (!b.missing_months) {
    let nav = 100
    for (const [i, r] of monthly.entries()) {
      check(same(nav * r!, pnl[i], 2e-7), 'Monthly return units')
      nav += pnl[i]!
    }
    check(same(nav, b.end_nav, 2.6e-8), 'Monthly P&L')
  }
}

function checkPair(row: z.infer<typeof comparison>, a: ResultBook, b: ResultBook, sessions: number) {
  const left = a.net_return === null ? null : a.end_nav! - 100
  const right = b.net_return === null ? null : b.end_nav! - 100
  const gap = left === null || right === null ? null : left - right
  const partial = [a, b].some((book) => book.status === 'partial_marks')
  check(
    same(left, row.left_pct) &&
      same(right, row.right_pct) &&
      same(gap, row.lift_pp) &&
      row.status === (gap === null ? 'unavailable' : partial ? 'provisional' : 'descriptive') &&
      row.profitable_improvement === (gap === null ? null : row.left_pct! > 0 && row.lift_pp! > 0),
    'Pairwise spread or status',
  )
  const first = [a.halt, b.halt].filter(Boolean).sort()[0] ?? null
  const { through_pp: x, after_pp: y, later_sessions: later } = row.halt
  check(
    row.halt.trigger === first &&
      row.halt.first ===
        (!first ? 'neither' : a.halt === b.halt ? 'tied' : a.halt === first ? 'left' : 'right') &&
      (!first ? later === null : later !== null && later < sessions),
    'First trigger',
  )
  check(
    (x === null && y === null) || (x !== null && y !== null && !!first && same(x + y, gap, 3e-9)),
    'Halt split',
  )
}

export function parsePreview(value: unknown) {
  return indexTables(preview.parse(value), 2001)
}

export function indexTables(doc: z.infer<typeof report>, start: 2001 | 2022) {
  const { months, sessions, coverage, scheduled, in_bounds, calendar_counts } = doc
  check(
    months.every(
      (m, i) => m === String(start + Math.floor(i / 12)) + '-' + String((i % 12) + 1).padStart(2, '0'),
    ),
    'Month labels',
  )
  check(
    sessions === calendar_counts.target_sessions &&
      calendar_counts.target_unobserved_count <= sessions &&
      in_bounds === scheduled - doc.rejected_boundary &&
      doc.max_opening_opportunities <= in_bounds,
    'Diagnostic window',
  )
  for (const c of Object.values(coverage)) {
    check(
      c.in_bounds_signals === in_bounds &&
        c.in_bounds <= c.panels &&
        c.panels <= scheduled &&
        c.panels - c.in_bounds <= doc.rejected_boundary &&
        c.in_bounds <= in_bounds &&
        Object.values(c.gates).reduce((x, y) => x + y, 0) === c.in_bounds,
      'Gate counts',
    )
    check(
      c.changed_sets + c.reordered_only <= c.in_bounds &&
        c.added <= c.wg_slots &&
        c.wg_slots <= 10 * c.in_bounds,
      'Selection counts',
    )
    for (const m of Object.values(c.matched))
      check(m.complete + m.missing === c.gates.ADMIT, 'Endpoint support')
  }
  const books = new Map<string, ResultBook>()
  for (const b of doc.books) {
    const id = key(b) + '/' + b.arm
    check(!books.has(id), 'Duplicate book')
    checkBook(b, doc)
    books.set(id, b)
  }
  const scenarios = new Map<string, SettingResult>()
  const intervals = new Map<string, z.infer<typeof daily>>()
  const momentum = new Map(
    doc.comparisons
      .filter((c) => c.pair === 'WG-M')
      .map((c) => [key({ ...c, sizing: 'ATR' }), c.lift_pp]),
  )
  const seen = new Set<string>()
  for (const row of doc.comparisons) {
    const { minimum, execution, fee_bp, slippage_bp, pair } = row
    const setting = { minimum, execution, fee_bp, slippage_bp, sizing: 'ATR' } as const
    const id = key(setting),
      name = id + '/' + pair
    check(!seen.has(name), 'Duplicate pair')
    seen.add(name)
    const [a, b] = pair.split('-').map((arm) => books.get(id + '/' + arm)!)
    check(a && b, 'Missing pair')
    checkPair(row, a, b, sessions)
    if (exported(setting)) {
      const d = validateInterval(row.daily, sessions)
      check(
        d.usable <= Math.min(a.daily_pairs, b.daily_pairs) &&
          d.usable >= a.daily_pairs + b.daily_pairs - d.possible,
        'Paired support',
      )
      intervals.set(name, d)
    } else absentDaily.parse(row.daily)
    if (pair === 'WG-W0') {
      const group = Object.fromEntries(arms.map((arm) => [arm, books.get(id + '/' + arm)])) as Record<
        Strategy,
        ResultBook
      >
      check(
        arms.every((arm) => group[arm]),
        'Missing strategy',
      )
      scenarios.set(id, {
        setting,
        books: group,
        lift: row.lift_pp,
        momentumLift: momentum.get(id) ?? null,
        profitableImprovement: row.profitable_improvement,
        split: row.halt,
        status: row.status,
      })
    }
  }
  return {
    historical: start === 2022,
    months,
    sessions,
    audit: doc,
    intervals,
    scenarios,
    scenario: (s: Setting) => scenarios.get(key(s))!,
  }
}
