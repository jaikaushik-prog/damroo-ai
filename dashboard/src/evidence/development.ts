// Reviewed public aggregates at a51203b. The units and populations below follow
// r3b/evidence.md. Tests compare each estimate and both intervals to that file.
// No daily series, fills, fitted models or synthetic books are inputs here.
export const study = {
  source: 'Historical development diagnostics',
  revision: 'a51203b',
  from: '2015-02-02',
  to: '2021-12-31',
  firstSignal: '2016-08-12',
  labels: 446,
  missingSessions: 18,
  brokenPairs: 36,
  verifiedKeys: 0,
  scheduled: 267,
  mature: 266,
  minimumInference: 20,
} as const

export const policies = ['60/60', '58/60'] as const
export type Policy = (typeof policies)[number]
export const intervals = ['HAC', 'Block'] as const
export type Method = (typeof intervals)[number]
export const ranks = ['M', 'F1', 'F2', 'F3', 'F4'] as const
export type Rank = (typeof ranks)[number]

function estimate(mean: number, low: number, high: number, blockLow: number, blockHigh: number) {
  return { mean, HAC: [low, high], Block: [blockLow, blockHigh] } as const
}
export type Estimate = ReturnType<typeof estimate>
export type Population = Record<Rank, Estimate | null>
export type Gate = {
  signals: number
  observed: number
  positive: number
  grossF: number
  high: number
  next: number
  rate: number
}

export type Findings = {
  four: number
  current: number
  history: number
  planned: number
  measured: number
  positive: number
  median: number
  // All three levels and spreads below use *common complete* dates.
  baskets: Record<'F' | 'B' | 'M', Estimate>
  spreads: Record<'FB' | 'FM' | 'BM', Estimate>
  full: Record<Rank, Estimate>
  shortlist: Population
  admit: Gate
  veto: Gate
  missedMean: number
  avoidedMean: number
  negative: number
  // Conditional F minus B means on measurable dates, in bp.
  withMarket: { count: number; mean: number }
  withoutMarket: { count: number; mean: number }
  measurableGate: number
  endpoints: { observed: number; eligible: number }
}

export const findings: Record<Policy, Findings> = {
  '60/60': {
    four: 117,
    current: 115,
    history: 100,
    planned: 117,
    measured: 110,
    positive: 55,
    median: -8.29,
    baskets: {
      F: estimate(72.34, 10.02, 134.65, 6.7, 130.85),
      B: estimate(85.74, 11.2, 160.27, 7.99, 158.75),
      M: estimate(94.2, 13.07, 175.32, 9.15, 176.22),
    },
    spreads: {
      FB: estimate(-13.4, -57.07, 30.27, -60.46, 32.97),
      FM: estimate(-21.86, -64.41, 20.68, -67.78, 22.47),
      BM: estimate(-8.46, -40.01, 23.08, -42.09, 18.58),
    },
    full: {
      M: estimate(0.0074, -0.0235, 0.0382, -0.0263, 0.0367),
      F1: estimate(0.0075, -0.0214, 0.0364, -0.0235, 0.0336),
      F2: estimate(0.0172, 0.0008, 0.0335, 0.0009, 0.0338),
      F3: estimate(0.0106, -0.0083, 0.0295, -0.0075, 0.0297),
      F4: estimate(0.0056, -0.025, 0.0363, -0.0239, 0.0376),
    },
    shortlist: {
      M: estimate(-0.0005, -0.0268, 0.0258, -0.0292, 0.0267),
      F1: null,
      F2: estimate(0.0134, -0.007, 0.0337, -0.0066, 0.0336),
      F3: estimate(0.0011, -0.0211, 0.0232, -0.0218, 0.0241),
      F4: estimate(0.0047, -0.0251, 0.0345, -0.0229, 0.0352),
    },
    admit: { signals: 89, observed: 84, positive: 48, grossF: 82.7, high: 15, next: 83, rate: 18.1 },
    veto: { signals: 11, observed: 9, positive: 4, grossF: -132.52, high: 6, next: 11, rate: 54.5 },
    missedMean: 389.8,
    negative: 5,
    avoidedMean: -550.39,
    withMarket: { count: 108, mean: -17.93 },
    withoutMarket: { count: 2, mean: 231.12 },
    measurableGate: 93,
    endpoints: { observed: 30692, eligible: 32693 },
  },
  '58/60': {
    four: 263,
    current: 139,
    history: 121,
    planned: 262,
    measured: 255,
    positive: 142,
    median: 23.51,
    baskets: {
      F: estimate(62.39, 19.22, 105.56, 19.0, 103.14),
      B: estimate(55.69, 2.11, 109.28, 1.04, 108.23),
      M: estimate(61.12, 6.32, 115.92, 3.38, 114.56),
    },
    spreads: {
      FB: estimate(6.7, -27.31, 40.7, -26.32, 38.93),
      FM: estimate(1.27, -29.29, 31.83, -29.19, 30.88),
      BM: estimate(-5.43, -23.86, 13.01, -23.79, 11.52),
    },
    full: {
      M: estimate(0.0046, -0.0152, 0.0243, -0.016, 0.024),
      F1: estimate(0.0081, -0.0115, 0.0277, -0.0126, 0.0273),
      F2: estimate(0.0098, -0.0029, 0.0225, -0.003, 0.0216),
      F3: estimate(-0.0057, -0.0173, 0.006, -0.0169, 0.007),
      F4: estimate(0.0206, 0.001, 0.0402, 0.0017, 0.0409),
    },
    shortlist: {
      M: estimate(-0.0095, -0.0301, 0.0111, -0.0304, 0.0104),
      F1: null,
      F2: estimate(0.0202, 0.0045, 0.0358, 0.0043, 0.0353),
      F3: estimate(-0.0046, -0.0196, 0.0103, -0.0195, 0.0107),
      F4: estimate(0.0187, -0.0016, 0.0391, 0.0009, 0.0397),
    },
    admit: { signals: 108, observed: 103, positive: 60, grossF: 66.72, high: 19, next: 101, rate: 18.8 },
    veto: { signals: 13, observed: 11, positive: 5, grossF: -144.1, high: 8, next: 13, rate: 61.5 },
    missedMean: 325.23,
    negative: 6,
    avoidedMean: -535.22,
    withMarket: { count: 132, mean: -12.94 },
    withoutMarket: { count: 123, mean: 27.77 },
    measurableGate: 114,
    endpoints: { observed: 70993, eligible: 73001 },
  },
}

// Post-result descriptive split. Never replace the strict primary estimate.
export const composition = {
  shared: { count: 110, strict: -13.4, sensitivity: -20.45 },
  extra: { count: 145, sensitivity: 27.29 },
} as const

// F1's prespecified B−M endpoint has one extra measurable zero per policy.
// The F5 interval is unavailable because too few veto cohorts were observed.
export const verdicts = {
  F1: {
    endpoint: 'B minus M per ten (bp)',
    strict: -8.38779,
    hac: [-39.65164, 22.87606],
    sensitivity: -5.40539,
    verdict: 'Inconclusive',
  },
  F2: {
    endpoint: 'Shortlist IC',
    strict: 0.01336,
    hac: [-0.00701, 0.03373],
    sensitivity: 0.02016,
    verdict: 'Inconclusive',
  },
  F3: {
    endpoint: 'Shortlist IC',
    strict: 0.00107,
    hac: [-0.02108, 0.02321],
    sensitivity: -0.00465,
    verdict: 'Inconclusive',
  },
  F4: {
    endpoint: 'Shortlist IC',
    strict: 0.00473,
    hac: [-0.02508, 0.03453],
    sensitivity: 0.01873,
    verdict: 'Inconclusive',
  },
  F5: {
    endpoint: 'High-RV rate difference',
    strict: 0.36473,
    hac: null,
    sensitivity: 0.42727,
    verdict: 'Inconclusive',
  },
} as const
