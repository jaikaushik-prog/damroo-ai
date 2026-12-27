import test from 'node:test'
import { plannedRisk } from '../src/math/stress.ts'
import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import { parseReport } from '../src/engine/contract.ts'
import { decision, execution } from '../src/engine/views.ts'
import { attribution } from '../src/engine/attribution.ts'
import { gateExample } from '../src/engine/gates.ts'
import { budget, rationale } from '../src/math/decision.ts'

test('planned risk uses the frozen limit for both fee estimates', () => {
  assert.equal(plannedRisk(20), 486720)
  assert.equal(plannedRisk(40), 499594)
})

const read = (name) => JSON.parse(readFileSync('.generated/' + name + '.json', 'utf8'))
const get = (id, fee) => {
  const report = parseReport(read(id + '-' + fee), fee)
  const signal = decision(read(id), report)
  const receipt = execution(report, signal)
  return { report, signal, receipt, audit: attribution(report, receipt) }
}

test('committee rationale is decision-close only, shared across subsequent outcomes and fees', () => {
  const { desk } = read('desk')
  const first = desk['01'][20]
  const memo = rationale(first)
  assert.equal(budget(first), 5000)
  assert.equal(memo.selected, 'B')
  assert.equal(memo.displaced, 'A')
  assert.equal(memo.delta, 13.75)
  assert.equal(memo.support.points, 16.25)
  assert.equal(memo.opposition.points, -7.5)
  for (const id of ['01', '02', '03'])
    for (const fee of [20, 40]) {
      assert.deepEqual(rationale(desk[id][fee]), memo)
      assert.doesNotMatch(
        JSON.stringify(desk[id][fee]),
        /attribution|ticket|matched|net_pnl|gross|choice|outcome|title/,
      )
    }
})

// Expected values are paise from the six independently generated C2C books.
for (const [id, fee, quantity, net, other, book, momentum, f1, ungated] of [
  ['01', 20, 900, 413100, -324000, 89100, -360000, -360000, 89100],
  ['01', 40, 859, 359062, -618480, -259418, -687200, -687200, -259418],
  ['02', 20, 900, -754560, -324000, -1078560, -360000, -360000, -1078560],
  ['02', 40, 859, -753171, -618480, -1371651, -687200, -687200, -1371651],
  ['03', 20, null, null, 0, 0, -360000, 0, 89100],
  ['03', 40, null, null, 0, 0, -687200, 0, -259418],
]) {
  test('reconcile ticket, peers, book, comparators and projected result · ' + id + ' / ' + fee, () => {
    const { signal, receipt, audit } = get(id, fee)
    const view = read('open-' + id + '-' + fee)
    assert.deepEqual(view.attribution, audit)
    assert.equal(signal.order?.quantity ?? null, quantity)
    assert.equal(receipt.ticket?.net ?? null, net)
    assert.equal(audit.count, quantity ? 9 : 0)
    assert.equal(audit.peers, other)
    assert.equal(audit.full, book)
    assert.equal((net ?? 0) + other, book)
    assert.equal(audit.f1Ticket, quantity ? f1 / 10 : null)
    const expected = { M: momentum, B: f1, F: book, U: ungated }
    for (const { key, total, increment } of audit.matched) {
      assert.equal(total, expected[key])
      assert.equal(increment, book - expected[key])
      assert.ok(Number.isSafeInteger(increment))
    }
    if (id === '02') {
      assert.equal(receipt.ticket.stop, '95.00')
      assert.equal(receipt.ticket.sell.price, '92.00')
    }
    assert.equal(receipt.choice.D_over_K, 0.005)
  })
}

test('no research fixture or mismatched opening fills in decision attribution', () => {
  const { report, receipt } = get('01', 20)
  const lab = parseReport(read('lab-20'), 20)
  assert.throws(() => attribution(get('03', 20).report, get('03', 40).receipt))
  assert.throws(() => attribution(lab, receipt))
  assert.throws(() => attribution(report, get('02', 20).receipt))
  assert.throws(() => attribution(report, get('01', 40).receipt))
  for (const mutate of [
    (x) => x.arms.M.events.pop(),
    (x) => (x.arms.B.events[1].cash = '1.00'),
    (x) => (x.arms.U.summary.mean_confirmed_exposure = 0.1),
    (x) => (x.arms.F.summary.charges = '0.00'),
    (x) => (x.arms.F.events[2].quantity = 1),
    (x) => (x.arms.F.summary.net_pnl = null),
    (x) => (x.arms.F.daily.at(-1).holdings.A = 1),
  ]) {
    const copy = structuredClone(report)
    mutate(copy)
    assert.throws(() => attribution(copy, receipt))
  }
  for (const missing of [undefined, null, {}, read('desk'), read('gates')]) {
    assert.throws(() => parseReport(missing, 20))
  }
})

test('R3A abstention preserves missing reason and does not turn into a veto', () => {
  const traces = read('gates')
  for (const k of ['supplied', 'veto', 'short', 'missing']) {
    const raw = read('gate-' + k)
    assert.deepEqual(traces[k], gateExample(raw, k))
    assert.throws(() => gateExample({ ...raw, source: 'historical' }, k))
    assert.throws(() => gateExample({ ...raw, schema: 'unknown' }, k))
    assert.throws(() => gateExample(raw, k === 'short' ? 'missing' : 'short'))
    assert.ok(!Object.hasOwn(traces[k], 'q'))
  }
  assert.equal(traces.supplied.decision, 'ADMIT')
  assert.equal(traces.short.decision, 'ABSTAIN')
  assert.equal(traces.short.missing_reason, 'INSUFFICIENT_HISTORY')
  assert.equal(traces.short.ungated, 'ADMIT')
  assert.equal(traces.missing.decision, 'ABSTAIN')
  assert.equal(traces.missing.missing_reason, 'MISSING_CURRENT_MARKET')
  assert.equal(traces.missing.ungated, 'ABSTAIN')
  assert.equal(traces.veto.decision, 'DISCRETIONARY_BLOCK')
  assert.equal(traces.veto.fallback, 'HMM_UNAVAILABLE_SIMPLE_FALLBACK')
  assert.equal(traces.veto.missing_reason, null)
  assert.equal(read('gate-short').c2b_v1, null)
  assert.equal(read('desk').desk['03'][20].gate, false)
})
