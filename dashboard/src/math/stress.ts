import type { Fee } from '../engine/contract'

// Standalone hypothetical sandbox. Assume the same ₹100 entry for all
// positions and a ₹10 lakh confirmed peak. All cash arithmetic is in paise.
export function caps(fee: Fee) {
  const limit = 102,
    distance = 5,
    capital = 1_000_000,
    traded = 18_360_000
  return [
    Math.floor((0.005 * capital) / (distance + ((2 * fee) / 10000) * limit)),
    Math.floor((0.1 * capital) / limit),
    Math.floor((0.005 * traded) / limit),
  ]
}
export function loss(price: number, fee: Fee) {
  const quantity = Math.min(...caps(fee))
  const purchase = quantity * 10000,
    sale = quantity * Math.round(price * 100)
  const charge = (notional: number) => Math.floor((notional * fee + 5000) / 10000)
  return purchase - sale + charge(purchase) + charge(sale)
}
export const halt = (nav: number, stale: boolean) => !stale && nav * 100 <= 100_000_000 * 92
export function reverse(delayed: number, fee: Fee) {
  const initial = loss(92, fee),
    late = loss(delayed, fee)
  const series = Array.from({ length: 11 }, (_, i) => initial * (10 - i) + late * i)
  return { series, first: series.findIndex((value) => halt(100_000_000 - value, false)) }
}
