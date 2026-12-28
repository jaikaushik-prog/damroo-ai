import { z } from 'zod'

import { active, tracked, comparators, times, sizes, key, schema, scope, exported } from './settings.ts'
import type { Active, Setting } from './settings.ts'

// Keep local browser validation compatible with a strict script policy.
if (typeof window !== 'undefined') z.config({ jitless: true })

const count = z.number().int().nonnegative()
const fraction = z.number().min(0).max(1)
const amount = z.number().nonnegative()
const rate = z.number().min(-1)
const settings = {
  minimum: z.union([z.literal(60), z.literal(58)]),
  execution: z.enum(times),
  fee_bp: z.union([z.literal(20), z.literal(40)]),
  slippage_bp: z.union([z.literal(0), z.literal(5), z.literal(10)]),
  sizing: z.enum(sizes),
}
const book = z.strictObject({
  ...settings,
  arm: z.enum([...active, 'BH10']),
  end_nav: amount,
  net_return: rate,
  cagr: rate,
  volatility: amount,
  sharpe: z.number().nullable(),
  max_drawdown: rate.max(0),
  mean_exposure: fraction,
  turnover: amount,
  fees: amount,
  slippage: amount,
  stop_shortfall: amount,
  sell_win_rate: fraction.nullable(),
  target_months: count,
  measured_months: count,
  target_rate: fraction.nullable(),
  daily_pairs: count,
  stale_days: count,
  halt: z.iso.date().nullable(),
  end_cash: amount,
  end_positions: count,
  unresolved: count,
  broken: count,
  selected: count,
  no_atr: count,
  ordered_cohorts: count,
  invested_cohorts: count,
  rolls: count,
  buys: count,
  sells: count,
  wins: count,
  scheduled: count,
  trim: count,
  stop: count,
  halt_sale: count,
  over_limit: count,
  missing_entry: count,
  unfunded: count,
  no_slot: count,
  forced_cancel: count,
  pending_skip: count,
  touches: count,
  blocked_exit_days: count,
  missing_held_bars: count,
  unresolved_clock_days_held: count,
  stale_marks: count,
  stale_skip: count,
  halt_skip: count,
  planned_above_budget: count,
  loss_breaches: count,
  stop_overruns: count,
  passive_max_end_weight: fraction.nullable(),
})
const difference = z.strictObject({
  ...settings,
  'F-B_pp': z.number(),
  'F-M_pp': z.number(),
  'F-U_pp': z.number(),
  'F-O1_pp': z.number(),
  'F-O2_pp': z.number(),
  'F-O3_pp': z.number(),
  'F-O4_pp': z.number(),
  'F-O5_pp': z.number(),
})
const endpoint = z.strictObject({
  minimum: settings.minimum,
  arm: z.enum(active),
  eligible: count,
  complete: count,
  missing: count,
  limit_rejects: count,
  mean_net: rate.nullable(),
})
const coverage = z.strictObject({
  panels: count,
  in_bounds: count,
  gates: z.strictObject({
    ADMIT: count,
    DISCRETIONARY_BLOCK: count,
    MISSING_CURRENT_MARKET: count,
    INSUFFICIENT_HISTORY: count,
  }),
})
const columns = z.array(z.string())
const rows = z.array(z.array(z.unknown()))
const envelope = z.strictObject({
  schema: z.literal(schema),
  scope: z.literal(scope),
  starting_nav: z.literal(100),
  calendar: z.array(z.iso.date()).length(1338),
  audit: z.strictObject({
    checked_stock_rows: count,
    outages: count,
    retained_keys: count,
    keys_with_scores: count,
    scheduled: z.literal(267),
    rejected_boundary: z.literal(1),
    coverage: z.strictObject({ '60': coverage, '58': coverage }),
  }),
  columns,
  books: rows.length(552),
  months: z.array(z.string()).length(65),
  monthly: z.array(z.array(rate.nullable()).length(65)).length(552),
  primary_nav: z.record(z.string(), z.array(amount.nullable()).length(1338)),
  comparison_columns: columns,
  differences: rows.length(48),
  endpoint_columns: columns,
  endpoints: rows.length(22),
})

type Series = (number | null)[]
export type Book = z.infer<typeof book> & {
  index: number
  monthly: Series
  nav: Series | null
  drawdown: Series | null
}
type Books = Record<Active, Book> & { BH10?: Book }
export type Scenario = { setting: Setting; books: Books; difference: z.infer<typeof difference> }
export type Portfolio = ReturnType<typeof parseAggregate>

function check(ok: unknown, message: string): asserts ok {
  if (!ok) throw new Error('C3C aggregate · ' + message)
}
function decoded<T extends z.ZodType>(shape: T, input: unknown, where: string): z.output<T> {
  const result = shape.safeParse(input)
  if (!result.success) {
    const error = result.error.issues[0]
    throw new Error('C3C aggregate · ' + where + ' ' + error.path.join('.') + ' · ' + error.message)
  }
  return result.data
}
function table<T extends z.ZodObject>(
  label: string,
  shape: T,
  names: string[],
  records: unknown[][],
): z.infer<T>[] {
  const fields = Object.keys(shape.shape)
  check(
    fields.length === names.length &&
      new Set(names).size === names.length &&
      fields.every((f) => names.includes(f)),
    label + ' columns do not match v1',
  )
  return records.map((row, index) => {
    check(row.length === names.length, label + ' row width at ' + index)
    return decoded(
      shape,
      Object.fromEntries(names.map((k, i) => [k, row[i]])),
      label + '[' + index + ']',
    )
  })
}

// Chart coordinates only. A stale close contributes neither a point nor a peak.
export function confirmedDrawdown(nav: Series, start: number) {
  let peak = start
  return nav.map((value) => {
    if (value === null) return null
    peak = Math.max(peak, value)
    return value / peak - 1
  })
}
const near = (a: number, b: number) => Math.abs(a - b) < 1e-8

export function parseAggregate(input: unknown) {
  check(
    input && typeof input === 'object' && 'schema' in input && input.schema === schema,
    'Unsupported or missing schema. Expected ' + schema,
  )
  const r = decoded(envelope, input, 'report')
  const { calendar, months, starting_nav: start, audit } = r
  check(
    calendar[0] === '2016-08-08' &&
      calendar.at(-1) === '2021-12-31' &&
      calendar.every((d, i) => i === 0 || calendar[i - 1] < d),
    'calendar is outside the published window or unordered',
  )
  check(
    [...new Set(calendar.map((d) => d.slice(0, 7)))].join() === months.join(),
    'month labels do not match the calendar',
  )
  for (const c of Object.values(audit.coverage)) {
    check(
      c.in_bounds <= c.panels &&
        c.panels <= audit.scheduled &&
        Object.values(c.gates).reduce((a, v) => a + v, 0) === c.in_bounds,
      'gate counts do not reconcile',
    )
  }
  const paths = Object.keys(r.primary_nav)
  check(paths.length === 8, 'expected exactly eight exported NAV paths')
  const groups = new Map<string, Partial<Books>>()
  const records = table('books', book, r.columns, r.books).map((b, index): Book => {
    const monthly = r.monthly[index],
      nav = r.primary_nav[String(index)] ?? null
    check(b.arm !== 'BH10' || b.sizing === 'EW', 'passive book outside EW')
    check(
      !!nav === (exported(b) && tracked.some((a) => a === b.arm)),
      'wrong NAV path binding at ' + index,
    )
    check(
      near(b.end_nav / start - 1, b.net_return) && (b.halt === null || calendar.includes(b.halt)),
      'return units or halt date at ' + index,
    )
    check(
      b.wins <= b.sells &&
        b.scheduled + b.trim + b.stop + b.halt_sale === b.sells &&
        b.stop_overruns <= b.stop &&
        b.loss_breaches <= b.sells,
      'inconsistent fill counts at ' + index,
    )
    check(
      b.sells === 0
        ? b.sell_win_rate === null
        : b.sell_win_rate !== null && near(b.sell_win_rate, b.wins / b.sells),
      'sell win rate at ' + index,
    )
    check(
      b.measured_months === monthly.filter((v) => v !== null).length &&
        b.target_months === monthly.filter((v) => v !== null && v >= 0.01).length,
      'monthly coverage at ' + index,
    )
    check(
      b.measured_months === 0
        ? b.target_rate === null
        : b.target_rate !== null && near(b.target_rate, b.target_months / b.measured_months),
      'target rate at ' + index,
    )
    const drawdown = nav ? confirmedDrawdown(nav, start) : null
    if (nav && drawdown) {
      check(nav[0] === start && nav.at(-1) === b.end_nav, 'NAV endpoints at ' + index)
      check(
        nav.filter((v) => v === null).length === b.stale_days &&
          nav.filter((v, i) => i > 0 && v !== null && nav[i - 1] !== null).length === b.daily_pairs,
        'missing NAV observations at ' + index,
      )
      check(
        near(Math.min(...drawdown.filter((v) => v !== null)), b.max_drawdown),
        'confirmed drawdown at ' + index,
      )
      check(!b.halt || nav[calendar.indexOf(b.halt)] !== null, 'unconfirmed halt at ' + index)
    }
    const entry = { ...b, monthly, index, nav, drawdown }
    const group = groups.get(key(b)) ?? {}
    check(!group[b.arm], 'duplicate book at ' + index)
    group[b.arm] = entry
    groups.set(key(b), group)
    return entry
  })
  const scenarios = new Map<string, Scenario>()
  for (const diff of table('differences', difference, r.comparison_columns, r.differences)) {
    const id = key(diff),
      group = groups.get(id)
    check(
      !scenarios.has(id) &&
        group &&
        active.every((a) => group[a]) &&
        !!group.BH10 === (diff.sizing === 'EW'),
      'duplicate setting or incomplete book group ' + id,
    )
    const books = group as Books
    for (const a of comparators)
      check(
        near((books.F.net_return - books[a].net_return) * 100, diff[`F-${a}_pp`]),
        'percentage-point difference for ' + id + ' ' + a,
      )
    const { minimum, execution, sizing, fee_bp, slippage_bp } = diff
    scenarios.set(id, {
      setting: { minimum, execution, sizing, fee_bp, slippage_bp },
      difference: diff,
      books,
    })
  }
  const endpoints = table('endpoints', endpoint, r.endpoint_columns, r.endpoints)
  check(
    new Set(endpoints.map((e) => e.minimum + e.arm)).size === 22 &&
      endpoints.every((e) => e.eligible === e.complete + e.missing),
    'invalid cohort endpoints',
  )
  function scenario(setting: Setting) {
    const s = scenarios.get(key(setting))
    check(s, 'No published setting ' + key(setting))
    return s
  }
  return { start, calendar, months, audit, records, scenarios, scenario, endpoints, scope: r.scope }
}
