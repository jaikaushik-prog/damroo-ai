import type { Decision } from '../engine/views'
import type { Factor } from '../engine/contract'

// A pairwise illustration on the unchanged F shortlist. The official O1 book
// also changes the screen, so it is only displayed from its Python report.
export function explain(data: Decision, enabled: Factor[]) {
  const points = (id: string) => {
    const row = data.ranking.find((x) => x.id === id)!
    const pieces = enabled.map((k) => (row.ranks[k] * 100) / enabled.length)
    const total = pieces.reduce((a, b) => a + b, 0)
    return { ranks: row.ranks, total }
  }
  const a = points('A'),
    b = points('B')
  return { a, b, delta: b.total - a.total }
}
