import type { Setting, Tracked } from './settings.ts'

// Reviewed R4A tables (1b64b8d). Net and DD are already percentages,
// unlike the fractions in C3C. D−P comes from the unrounded paired runs.
type Pair = {
  returnPct: number
  drawdownPct: number
  exposurePct: number
  changePp: number
}
export const withoutHalt = {
  60: {
    F: { returnPct: 7.78, drawdownPct: -9.8, exposurePct: 16.79, changePp: 16.27 },
    B: { returnPct: 23.49, drawdownPct: -8.69, exposurePct: 14.11, changePp: 30.88 },
    M: { returnPct: 20.62, drawdownPct: -14.11, exposurePct: 18.22, changePp: 27.68 },
    U: { returnPct: 4.65, drawdownPct: -16.37, exposurePct: 21.95, changePp: 10.17 },
  },
  58: {
    F: { returnPct: 2.48, drawdownPct: -13.12, exposurePct: 20.92, changePp: 11.17 },
    B: { returnPct: 17.87, drawdownPct: -10.64, exposurePct: 17.7, changePp: 24.82 },
    M: { returnPct: 7.64, drawdownPct: -21.56, exposurePct: 22.87, changePp: 13.08 },
    U: { returnPct: -3.91, drawdownPct: -20.9, exposurePct: 27.31, changePp: 2.05 },
  },
} as const satisfies Record<Setting['minimum'], Record<Tracked, Pair>>

// Strict F only. The month includes costs. Counts and concentration
// describe the same history and are never additional accounting entries.
export const strictLoss = {
  grossNav: -4.6382,
  feeNav: -3.8442,
  netNav: -8.4824,
  month: '2018-09',
  monthNav: -7.9,
  losingMonths: 7,
  sharePct: 48.22,
  atTrigger: 91.53,
  afterTrigger: -0.01,
} as const

// A3E uses B's completed liquidation, one day after its halt decision.
export const lastSale = { date: '2017-09-28', leadPp: 0.92 } as const
