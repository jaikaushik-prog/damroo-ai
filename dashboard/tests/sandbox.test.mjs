import test from 'node:test'
import assert from 'node:assert/strict'
import { burst, illustration, recovery, residual, shock, syntheticDay } from '../src/math/paths.ts'
import { caps, halt, loss, reverse } from '../src/math/stress.ts'
import { clock } from '../src/math/format.ts'
import { readFileSync } from 'node:fs'
const { A, B, M } = syntheticDay('Complete', 'Burst')
test('schematic keeps every binding knot and stops at the signal', () => {
  const { paths } = JSON.parse(readFileSync('.generated/desk.json', 'utf8'))
  const series = illustration(paths)
  for (const id of ['A', 'B']) {
    assert.equal(series[id].length, 61)
    assert.deepEqual(
      series[id].filter((_, i) => i % 5 === 0),
      paths[id],
    )
  }
})
test('session clock has 75 returns with actual opening boundary', () => {
  assert.equal(clock(0), '09:15')
  assert.equal(clock(75), '15:30')
  assert.equal(M.length, 76)
})
test('F2 searches complete six-return runs, with no negative reward or bridging', () => {
  assert.deepEqual(burst(A, M, 75), { start: 12, best: 116, valid: 70 })
  assert.ok(burst(B, M, 75).best < burst(A, M, 75).best)
  assert.equal(burst(A, M, 5).best, null)
  assert.equal(
    burst(
      M.map((v, i) => v - i),
      M,
      75,
    ).best,
    0,
  )
  const path = syntheticDay('Missing bar', 'Burst')
  assert.equal(burst(path.A, path.M, 75).valid, 63)
  assert.equal(residual(path.A, path.M, 12, 18), null)
})
test('F3 cannot report before 30 minutes of follow-up', () => {
  assert.deepEqual(shock(M, 29), { status: 'Searching', start: -1 })
  assert.equal(shock(M, 35).status, 'Follow-up pending')
  assert.deepEqual(shock(M, 36), { status: 'Complete', start: 27 })
  assert.equal(residual(A, M, 27, 30), 49)
  assert.equal(residual(A, M, 30, 36), -63)
  assert.equal(residual(B, M, 30, 36), -3)
})
test('F3 rejects missing earlier slots and missing follow-up without replacement', () => {
  assert.equal(shock(M.with(1, null), 75).status, 'Ambiguous')
  assert.equal(shock(M.with(32, null), 75).status, 'Unobservable')
})
test('F4 uses first passage with overshoot and no forward completion', () => {
  assert.equal(recovery(M, 55).status, 'In progress')
  assert.deepEqual(recovery(M, 56), { anchor: 25, trigger: 29, end: 56, status: 'Complete' })
  assert.equal(recovery(M.with(60, null), 75).end, 56)
  assert.deepEqual(recovery([0, 0, -40, 8], 3), { anchor: 1, trigger: 2, end: 3, status: 'Complete' })
})
test('F4 distinguishes an observed non-recovery from a hole', () => {
  assert.equal(recovery(syntheticDay('Incomplete', 'Recovery').M, 75).status, 'Incomplete')
  assert.equal(recovery(syntheticDay('Missing bar', 'Recovery').M, 75).status, 'Unobservable')
})
test('an edited future cannot alter partial event checks', () => {
  const changed = M.map((v, i) => (i > 31 ? -10000 : v))
  for (const fn of [shock, recovery]) assert.deepEqual(fn(M, 31), fn(changed, 31))
  assert.deepEqual(burst(A, M, 31), burst(A, changed, 31))
})
test('risk sizing stress and the gap example use charges on both sides', () => {
  assert.deepEqual(caps(20), [924, 980, 900])
  assert.equal(Math.min(...caps(40)), 859)
  assert.equal(loss(92, 20), 754560)
  assert.equal(loss(92, 40), 753171)
})
test('reverse stress crosses at one or three delayed names and handles no crossing', () => {
  assert.equal(reverse(85, 20).first, 1)
  assert.equal(reverse(90, 20).first, 3)
  assert.equal(reverse(92, 20).first, -1)
})
test('inclusive 8% halt requires a confirmed close', () => {
  assert.equal(halt(92000000, false), true)
  assert.equal(halt(92000001, false), false)
  assert.equal(halt(91000000, true), false)
})
