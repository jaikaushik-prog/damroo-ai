// Public C3C v1, published at 51b166a. No price, order or ticket inputs.
export const schema = 'fortitude.c3c.aggregate.v1'
export const scope =
  'Exploratory development simulation. As-stored prices, assumed fills. Economic adjustments and investability unverified.'
export const reserved = Object.freeze({ source: 'Reserved evaluation', status: 'Sealed' } as const)
export const active = ['F', 'B', 'M', 'U', 'MG', 'R', 'O1', 'O2', 'O3', 'O4', 'O5'] as const
export const tracked = ['F', 'B', 'M', 'U'] as const
export const comparators = ['B', 'M', 'U', 'O1', 'O2', 'O3', 'O4', 'O5'] as const
export const fees = [20, 40] as const
export const slips = [0, 5, 10] as const
export const times = ['09:20', '09:25'] as const
export const minima = [60, 58] as const
export const sizes = ['ATR', 'EW'] as const
export type Active = (typeof active)[number]
export type Tracked = (typeof tracked)[number]
export type Arm = Active | 'BH10'
export type Setting = {
  minimum: (typeof minima)[number]
  execution: (typeof times)[number]
  fee_bp: (typeof fees)[number]
  slippage_bp: (typeof slips)[number]
  sizing: (typeof sizes)[number]
}
export const primary: Setting = {
  minimum: 60,
  execution: '09:20',
  fee_bp: 20,
  slippage_bp: 0,
  sizing: 'ATR',
}
export const key = (s: Setting) => [s.minimum, s.execution, s.fee_bp, s.slippage_bp, s.sizing].join('/')
export const exported = (s: Setting) =>
  s.execution === primary.execution &&
  s.fee_bp === primary.fee_bp &&
  s.slippage_bp === 0 &&
  s.sizing === 'ATR'
