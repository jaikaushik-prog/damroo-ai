import type { Decision } from '../engine/views'
import { factors } from '../engine/keys.ts'
import { explain } from './compare.ts'

export type Pick = 'A' | 'B' | 'Cash'
export const names = ['Residual momentum', 'Durability', 'Shock defence', 'Recovery'] as const
export const questions = [
  'How much strength remains beyond market exposure?',
  'How dependent is momentum on one exceptional burst?',
  'Does relative strength persist after market shocks?',
  'Does strength remain after the market recovers?',
  'Should the portfolio accept new exposure?',
]
export const stock = (pick: Pick) => (pick === 'Cash' ? 'Cash' : 'Stock ' + pick)
// P03 policy labels. The engine owns the actual share quantity, limit and distance.
export const budget = (d: Decision) => Number(d.initial) * 0.005

// Deliberately accepts only a decision-close snapshot. Relative contributions
// refer to the pre-gate selection, even when F5 blocks the whole group.
export function rationale(d: Decision) {
  const { a, b, delta } = explain(d, [...factors])
  const contributions = factors
    .map((key, i) => ({
      label: key.toUpperCase() + ' · ' + names[i],
      points: (b.ranks[key] - a.ranks[key]) * d.weights[key] * 100,
    }))
    .sort((x, y) => y.points - x.points)
  const selected = d.selections.F.find((id) => !d.selections.B.includes(id))
  const displaced = d.selections.B.find((id) => !d.selections.F.includes(id))
  return { selected, displaced, delta, support: contributions[0], opposition: contributions.at(-1)! }
}
