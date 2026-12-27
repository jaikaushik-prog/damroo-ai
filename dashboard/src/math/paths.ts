// All examples in this module are independent illustrations. No signal is
// estimated here and no value is fed back into the Python ledger.
export const examples = ['Burst', 'Shock', 'Recovery'] as const
export type Example = (typeof examples)[number]
export type Variant = 'Complete' | 'Incomplete' | 'Missing bar'
export type Series = (number | null)[]

function interpolate(anchors: number[][], length: number, amplitude: number, phase: number) {
  return Array.from({ length }, (_, i) => {
    const end = anchors.findIndex(([k]) => k >= i)
    const [b, v] = anchors[end]
    if (i === b) return v
    const [a, u] = anchors[end - 1]
    const t = (i - a) / (b - a)
    const detail = Math.sin(i * 1.81 + phase) + 0.75 * Math.cos(i * 2.79 + phase)
    return u + (v - u) * t + amplitude * detail * Math.sin(Math.PI * t)
  })
}

// Keep the 13 five-session knots from the supplied sketch. Insert daily
// illustration points to show a sharp jump without implying a historical path.
export function illustration(paths: { A: number[]; B: number[] }) {
  const knots = (a: number[]) => a.map((v, i) => [i * 5, v])
  const a = knots(paths.A)
  a.splice(6, 0, [27, 101.14], [28, 110.12])
  return { A: interpolate(a, 61, 0.58, 0), B: interpolate(knots(paths.B), 61, 0.46, 2) }
}

// Log basis points since open. A common illustrative external reference and
// beta of one let readers check all residuals by subtraction.
const market = [
  [0, 0],
  [5, 6],
  [12, 1],
  [18, 13],
  [23, 10],
  [27, 18],
  [28, -9],
  [29, -28],
  [30, -62],
  [32, -67],
  [36, -54],
  [40, -41],
  [44, -49],
  [49, -15],
  [52, -4],
  [55, 9],
  [56, 21],
  [62, 14],
  [68, 26],
  [75, 18],
]
const residualA = [
  [0, 0],
  [6, 3],
  [12, -6],
  [13, 5],
  [14, 26],
  [15, 35],
  [16, 73],
  [17, 94],
  [18, 110],
  [24, 106],
  [27, 101],
  [30, 150],
  [32, 124],
  [36, 87],
  [42, 80],
  [49, 82],
  [56, 72],
  [61, 82],
  [68, 75],
  [75, 91],
]
const residualB = [
  [0, 0],
  [6, 11],
  [12, 16],
  [18, 25],
  [23, 32],
  [27, 36],
  [30, 82],
  [32, 76],
  [36, 79],
  [40, 86],
  [45, 85],
  [50, 92],
  [56, 99],
  [62, 110],
  [68, 106],
  [75, 117],
]
export function syntheticDay(variant: Variant, example: Example) {
  const m = interpolate(market, 76, 3, 0)
  const a = interpolate(residualA, 76, 4, 3)
  const b = interpolate(residualB, 76, 3, 1)
  if (variant === 'Incomplete') for (let i = 50; i < m.length; i++) m[i] = Math.min(m[i] - 52, -17)
  const hole =
    variant === 'Missing bar' ? (example === 'Burst' ? 15 : example === 'Shock' ? 34 : 41) : -1
  const series = (r: number[]) => m.map((v, i) => (i === hole ? null : v + r[i]))
  return { A: series(a), B: series(b), M: series(m.map(() => 0)) }
}

export function move(values: Series, start: number, end: number) {
  const a = values[start],
    b = values[end]
  return a == null || b == null || values.slice(start, end + 1).includes(null) ? null : b - a
}
export function residual(stock: Series, market: Series, start: number, end: number) {
  const s = move(stock, start, end),
    m = move(market, start, end)
  return s == null || m == null ? null : s - m
}
export function burst(stock: Series, market: Series, through: number) {
  let best = 0,
    start = -1,
    valid = 0
  for (let i = 0; i + 6 <= through; i++) {
    const r = residual(stock, market, i, i + 6)
    if (r == null) continue
    valid++
    if (r > best) {
      best = r
      start = i
    }
  }
  return { start, best: valid ? best : null, valid }
}
export function shock(m: Series, through: number) {
  // Fixed synthetic same-slot fifth percentile of −35 log bp for every slot.
  for (let i = 0; i <= 66 && i + 3 <= through; i += 3) {
    const drop = move(m, i, i + 3)
    if (drop == null) return { status: 'Ambiguous', start: -1 }
    if (drop <= -35) {
      if (move(m, i + 3, Math.min(through, i + 9)) == null) return { status: 'Unobservable', start: i }
      return { status: through < i + 9 ? 'Follow-up pending' : 'Complete', start: i }
    }
  }
  return { status: through < 69 ? 'Searching' : 'No shock', start: -1 }
}
export function recovery(m: Series, through: number) {
  let anchor = 0,
    trigger = -1
  for (let i = 0; i <= through; i++) {
    const v = m[i]
    if (v == null) return { status: 'Unobservable', anchor, trigger, end: -1 }
    if (trigger < 0) {
      if (v >= m[anchor]!) anchor = i
      if (v <= m[anchor]! - 40) trigger = i
    } else if (v >= m[anchor]! - 5) return { status: 'Complete', anchor, trigger, end: i }
  }
  return {
    status:
      through < 75
        ? trigger < 0
          ? 'Searching'
          : 'In progress'
        : trigger < 0
          ? 'No decline'
          : 'Incomplete',
    anchor,
    trigger,
    end: -1,
  }
}
