// Dashboard-side draft only. No C3C importer or data route exists.
// The only constructible state in this release has no observations.
import type { Policy } from './development.ts'

// Frozen dimensions in config/c3c.json. C3C uses fractional quantities
// and a starting NAV of 100. No rupee reports or R3B spreads fit this row.
export interface PortfolioAggregateV1 {
  readonly policy: Policy
  readonly executionIST: '09:20' | '09:25'
  readonly feeBpsPerSide: 20 | 40
  readonly slippageBpsPerSide: 0 | 5 | 10
  readonly sizing: 'ATR' | 'EW'
  readonly strategy: 'M' | 'MG' | 'B' | 'F' | 'U' | 'R' | 'O1' | 'O2' | 'O3' | 'O4' | 'O5'
  readonly sessions: number
  readonly confirmedCloses: number
  readonly netReturnFraction: number | null
  readonly maxConfirmedDrawdownFraction: number | null
  readonly meanConfirmedExposureFraction: number | null
  readonly feesNavUnits: number | null
  readonly slippageNavUnits: number | null
}

export interface PortfolioResultsV1 {
  readonly schema: 'fortitude.dashboard.c3c.aggregate.v1'
  readonly source: 'Modelled portfolio simulation'
  readonly status: 'Pending'
  readonly reviewRevision: null
  readonly rows: readonly PortfolioAggregateV1[] & readonly []
}

export const portfolioResults = Object.freeze({
  schema: 'fortitude.dashboard.c3c.aggregate.v1',
  source: 'Modelled portfolio simulation',
  status: 'Pending',
  reviewRevision: null,
  rows: Object.freeze([] as const),
} satisfies PortfolioResultsV1)
export const reserved = Object.freeze({ source: 'Reserved evaluation', status: 'Sealed' } as const)
