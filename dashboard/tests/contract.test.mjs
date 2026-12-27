import test from 'node:test'
import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import { parseReport, labels, ids } from '../src/engine/contract.ts'
import { decision, execution, paise, research } from '../src/engine/views.ts'
import { explain } from '../src/math/compare.ts'

const read = (name) => JSON.parse(readFileSync('.generated/' + name + '.json', 'utf8'))
const get = (id, fee = 20) => parseReport(read(id + '-' + fee), fee)
const win = get('01'),
  loss = get('02'),
  veto = get('03')
const snapshot = decision(read('01'), win)
const changed = (value, change) => {
  const copy = structuredClone(value)
  change(copy)
  return copy
}

test('versioned labels bind all three synthetic cases', () => {
  const raw = read('labels')
  assert.deepEqual(
    labels.parse(raw).cases.map((c) => c.id),
    ids,
  )
  assert.throws(() => labels.parse({ ...raw, source: 'development' }))
})
test('full long report uses matched sessions, fractional returns and separate edge months', () => {
  const lab = research(get('lab'))
  assert.equal(lab.arms.F.days.length, 31)
  assert.equal(lab.arms.F.summary.net_pnl, '1366.40')
  assert.equal(lab.arms.F.summary.net_return, 0.0013664)
  assert.equal(lab.contrasts['F-B'].paired_days, 31)
  assert.equal(lab.arms.F.months[0].target_met, false)
  assert.equal(lab.arms.F.months[1].target_met, null)
  assert.equal(lab.arms.F.summary.evaluated_months, 1)
  assert.equal(lab.panels.at(-1).reason, 'BLOCK_BOUNDARY')
  assert.equal(lab.coverage.measured, 6)
})
test('signal is identical when a later open causes a stop', () => {
  for (const fee of [20, 40]) {
    const { desk } = read('desk')
    assert.deepEqual(desk['01'][fee], desk['02'][fee])
  }
  assert.deepEqual(snapshot, decision(read('02'), loss))
  assert.doesNotMatch(
    JSON.stringify(snapshot),
    /labels|summary|daily|events|net_pnl|overshoot|Profitable|Gap loss/,
  )
})
test('future events, prices, summaries and outcomes cannot change the decision projection', () => {
  const scenario = changed(read('01'), (v) => {
    v.sessions[3].prints[0].open = 3
  })
  const report = changed(win, (v) => {
    v.arms.F.events = []
    v.arms.F.daily = []
    v.arms.F.summary = null
    v.selection = null
  })
  assert.deepEqual(decision(scenario, report), snapshot)
})
test('percentiles explain the F2 reversal without modifying engine selections', () => {
  const all = explain(snapshot, ['f1', 'f2', 'f3', 'f4'])
  assert.equal(all.a.total, 46.25)
  assert.equal(all.b.total, 60)
  assert.equal(all.delta, 13.75)
  assert.equal(explain(snapshot, ['f1']).delta.toFixed(2), '-5.00')
  assert.ok(explain(snapshot, ['f1', 'f3', 'f4']).delta < 0)
  assert.deepEqual(
    ['M', 'B', 'F', 'O2'].map((k) => snapshot.selections[k][9]),
    ['A', 'A', 'B', 'A'],
  )
})
test('veto preserves ranks and gross attribution but has no ticket', () => {
  const d = decision(read('03'), veto),
    r = execution(veto, d)
  assert.deepEqual(d.ranking, snapshot.ranking)
  assert.equal(d.reasons.R, 'SIMPLE_BLOCK')
  assert.equal(d.reasons.F, 'F5_BLOCK')
  assert.equal(d.order, null)
  assert.equal(r.ticket, null)
  assert.equal(r.choice.D_over_K, 0.005)
  assert.equal(r.summary.F.net_pnl, '0.00')
  assert.equal(r.summary.U.net_pnl, '891.00')
})
test('per-fill paise reconcile the winning ticket separately from the book', () => {
  const { ticket, summary, days } = execution(win, snapshot)
  assert.equal(ticket.net, 413100)
  assert.equal(ticket.costs, 36900)
  assert.equal(summary.F.net_pnl, '891.00')
  assert.equal(ticket.sell.cash, '192511.00')
  assert.equal(days[0].cash, '98200.00')
  assert.equal(days[0].actions[0].action, 'HOLD')
  assert.equal(days[4].actions[0].action, 'SELL')
})
test('gap loss keeps the sign and overshoot despite the positive fixed-horizon spread', () => {
  const r = execution(loss, snapshot)
  assert.equal(r.ticket.net, -754560)
  assert.equal(r.ticket.overshoot, '3.00')
  assert.equal(r.ticket.stop, '95.00')
  assert.equal(r.summary.F.net_pnl, '-10785.60')
  assert.deepEqual(r.choice, execution(win, snapshot).choice)
})
test('40 bp case comes from a resized book with positive B and negative book P&L', () => {
  const r = get('01', 40),
    d = decision(read('01'), r),
    out = execution(r, d)
  assert.equal(d.order.quantity, 859)
  assert.equal(out.ticket.net, 359062)
  assert.equal(out.summary.F.net_pnl, '-2594.18')
})
test('missing or mismatched sales cannot create a closed receipt', () => {
  const partial = changed(win, (x) => {
    x.arms.F.events = x.arms.F.events.filter((e) => e.action === 'BUY')
  })
  assert.throws(() => execution(partial, snapshot))
  const none = changed(win, (x) => {
    x.arms.F.events = []
  })
  assert.equal(execution(none, snapshot).ticket, null)
  const duplicate = changed(win, (x) => {
    x.arms.F.events.push(x.arms.F.events.find((e) => e.symbol === 'B'))
  })
  assert.throws(() => execution(duplicate, snapshot))
})
test('mismatched scenario date, momentum unit and gate are rejected', () => {
  for (const mutate of [
    (v) => (v.panels[0].date = '2001-01-04'),
    (v) => (v.panels[0].stocks[0].momentum = 12),
    (v) => (v.panels[0].f5 = false),
    (v) => (v.source = 'historical'),
  ])
    assert.throws(() => decision(changed(read('01'), mutate), win))
})
test('INR strings require precise paise', () => {
  assert.equal(paise('-7545.60'), -754560)
  for (const n of ['1', '1.0', '1.001', '1e2', 'NaN', '1,000.00']) assert.throws(() => paise(n))
})
for (const [name, mutate] of Object.entries({
  history: (r) => (r.source = 'historical'),
  summary: (r) => (r.schema = 'fortitude.c2b.summary.v1'),
  fee: (r) => (r.config.fee_bps_per_side = 40),
  proceeds: (r) => (r.config.same_open_proceeds = true),
  weight: (r) => (r.config.arms.F.weights.f1 = 25),
  gate: (r) => (r.config.arms.F.gate = null),
  rank: (r) => (r.arms.F.cohorts[0].ranking[0].ranks.f1 = 99),
  missing: (r) => delete r.arms.F.cohorts[0].ranking[0].ranks.f2,
  timestamp: (r) => (r.arms.F.events[0].instant = '2001-01-05T09:15:00+05:30'),
  unit: (r) => (r.arms.F.summary.net_return = 0.0891),
  charge: (r) => (r.arms.F.events[0].charge = '18000.00'),
  stale: (r) => (r.arms.F.daily[0].stale = true),
  alignment: (r) => (r.arms.F.daily[1].date = r.arms.F.daily[0].date),
  nonfinite: (r) => (r.arms.F.daily[0].exposure = Infinity),
  score: (r) => (r.arms.F.cohorts[0].ranking[0].score = 0.22),
  dailyReturn: (r) => (r.arms.F.daily[0].net_return = -0.09),
  exposure: (r) => (r.arms.F.daily[0].exposure = 0.009),
  missingArm: (r) => delete r.arms.O5,
}))
  test('reject malformed report · ' + name, () =>
    assert.throws(() => parseReport(changed(win, mutate), 20)),
  )
