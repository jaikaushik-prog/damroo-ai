import { z } from 'zod'
import { indexTables, report } from './validation.ts'
import { key } from './settings.ts'
import { reference } from './validationSettings.ts'

// Only the reviewed publication may enter the historical route. Hash the
// exact public file from 01b8861, including its original number formatting.
const publication = '38d145daebfc734b679a402c4a254ae4a396dd3c79628f1ebc448ad6487a00b8'
const count = z.int().nonnegative()
const summary = z.object({
  positive: count,
  failed: count,
  missing: count,
  primary: z.boolean().nullable(),
  all_settings: z.boolean().nullable(),
})
const checks = z.object({
  positive_lift: summary,
  left_profitable: summary,
  right_profitable: summary,
  profitable_improvement: summary,
})
const unavailable = z.object({ status: z.literal('unavailable'), reason: z.string().min(1) })
const historical = report.extend({
  block: z.literal('validation'),
  evidence: z.literal('historical_simulation'),
  period: z.tuple([z.literal('2022-01-01'), z.literal('2023-12-31')]),
  engine_revision: z.literal('75ee3d93243b317457b5dccdf2904cf000d642c6'),
  strategies: z.strictObject({
    W0: z.literal('Equal factor weights'),
    WG: z.literal('Group-balanced weights'),
    M: z.literal('Momentum'),
    B: z.literal('F1 only'),
    MG: z.literal('Momentum with gate'),
  }),
  robustness: z.object({ 'WG-W0': checks, 'WG-M': checks }),
  limitations: z.array(z.string().min(1)).min(1),
  unsupported: z.object({
    adjusted_alpha: unavailable,
    statistical_superiority: unavailable,
    matched_intervals: unavailable,
    equal_exposure: unavailable,
  }),
})

function reconcile(
  expected: z.infer<typeof summary>,
  flags: (boolean | null)[],
  primary: boolean | null,
) {
  const positives = flags.filter(Boolean).length
  const missing = flags.filter((v) => v === null).length
  const failed = flags.length - missing - positives
  if (
    flags.length !== 24 ||
    positives !== expected.positive ||
    missing !== expected.missing ||
    failed !== expected.failed ||
    expected.primary !== primary ||
    expected.all_settings !== (failed ? false : missing ? null : true)
  ) {
    throw Error('C5B robustness summary disagrees with portfolio pairs')
  }
}

export async function readHistorical(raw: string) {
  const value: unknown = JSON.parse(raw)
  const doc = historical.parse(value)
  const tables = indexTables(doc, 2022)
  for (const pair of ['WG-W0', 'WG-M'] as const) {
    const rows = doc.comparisons.filter((c) => c.pair === pair)
    const primary = rows.find((c) => key({ ...c, sizing: 'ATR' }) === key(reference))!
    const result = doc.robustness[pair]
    for (const [flag, metric] of [
      ['positive_lift', 'lift_pp'],
      ['left_profitable', 'left_pct'],
      ['right_profitable', 'right_pct'],
    ] as const) {
      const sign = (r: typeof primary) => (r[metric] === null ? null : r[metric] > 0)
      reconcile(result[flag], rows.map(sign), sign(primary))
    }
    reconcile(
      result.profitable_improvement,
      rows.map((r) => r.profitable_improvement),
      primary.profitable_improvement,
    )
  }
  const bytes = new TextEncoder().encode(raw)
  const actual = Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256', bytes)), (byte) =>
    byte.toString(16).padStart(2, '0'),
  ).join('')
  if (actual !== publication) throw Error('C5B export differs from the approved publication')
  return {
    ...tables,
    summary: doc.robustness['WG-W0'],
    momentum: doc.robustness['WG-M'],
    limitations: doc.limitations,
  }
}

export type HistoricalValidation = Awaited<ReturnType<typeof readHistorical>>
