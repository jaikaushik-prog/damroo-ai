import type { Fee } from '../engine/contract'

// Standalone hypothetical sandbox. Assume the same ₹100 entry for all
// positions and a ₹10 lakh confirmed peak. All cash arithmetic is in paise.
const limit = 10_200,
  distance = 500,
  capital = 100_000_000,
  traded = 1_836_000_000
const riskScaled = (fee: Fee) => distance * 10_000 + 2 * fee * limit
export function caps(fee: Fee) {
  return [
    Math.floor((50 * capital) / riskScaled(fee)),
    Math.floor(capital / (10 * limit)),
    Math.floor(traded / (200 * limit)),
  ]
}
// P03 planned loss uses the limit for both fee estimates. Round only the
// estimate for the entire position. Actual sandbox fees use each fill price.
export function plannedRisk(fee: Fee) {
  return Math.floor((Math.min(...caps(fee)) * riskScaled(fee) + 5_000) / 10_000)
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
