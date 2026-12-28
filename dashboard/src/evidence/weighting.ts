import type { Setting } from './settings.ts'

// Published exploratory development summaries only. These are score coefficients,
// never portfolio allocations. F5 is common to both admission rules.
export const votes = {
  W0: [1, 1, 1, 1],
  WG: [2, 2, 1, 1],
} as const
export type Method = keyof typeof votes

type Summary = {
  netPct: number
  drawdownPct: number
  sharpe: number
  halt: string | null
}
type Comparison = Record<Method, Summary> & {
  spreadPp: number
  adjustedDailyHacBp: readonly [number, number]
  liftBp: number
  liftHacBp: readonly [number, number]
}

// R4C (57e1407) · Independent ATR books, WG minus each comparator and P03 adjustment.
// R4D (3da2fa0) · Choice uncertainty, Net lift / Common. Only this last measure
// uses the 82 complete shared dates. Percentages are already in percentage units.
export const comparisons = {
  60: {
    W0: { netPct: -8.48, drawdownPct: -8.67, sharpe: -0.35, halt: '2018-09-24' },
    WG: { netPct: 24.29, drawdownPct: -5.62, sharpe: 0.75, halt: null },
    spreadPp: 32.78,
    adjustedDailyHacBp: [-0.467, 3.442],
    liftBp: 25.61,
    liftHacBp: [-0.32, 51.54],
  },
  58: {
    W0: { netPct: -8.69, drawdownPct: -8.88, sharpe: -0.47, halt: '2017-09-25' },
    WG: { netPct: -9.17, drawdownPct: -9.17, sharpe: -0.55, halt: '2017-09-27' },
    spreadPp: -0.48,
    adjustedDailyHacBp: [-0.427, 0.119],
    liftBp: 25.32,
    liftHacBp: [-1.43, 52.06],
  },
} as const satisfies Record<Setting['minimum'], Comparison>

// R4D · These are differences between the two WG books, never WG minus W0.
// Period contributions are changes in the strict lead on initial NAV 100.
// Use published precision to avoid subtracting two rounded headline returns.
export const coverage = {
  matchedDates: 82,
  identicalAdmissions: 11,
  extraInvestments: 2,
  extraNetNav: -3.4588,
  commonOffsetNav: 0.1042,
  haltLine: 92,
  atHalt: {
    60: { before: 96.1182, close: 94.38 },
    58: { before: 92.7132, close: 91.0255 },
  },
  liquidation: '2017-09-28',
  laterStrictInvestments: 74,
  throughHaltPp: 3.3545,
  liquidationPp: 0.5574,
  afterLiquidationPp: 29.5565,
  terminalPp: 33.4685,
} as const
export const afterHaltPp = coverage.liquidationPp + coverage.afterLiquidationPp
export const afterHaltShare = afterHaltPp / coverage.terminalPp
