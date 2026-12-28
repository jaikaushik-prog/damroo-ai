import { readFileSync } from 'node:fs'
import { createHash } from 'node:crypto'
import test from 'node:test'
import assert from 'node:assert/strict'
import { readHistorical } from '../src/evidence/historicalValidation.ts'
import { parsePreview } from '../src/evidence/validation.ts'
import { key, exported } from '../src/evidence/settings.ts'
import { reference } from '../src/evidence/validationSettings.ts'

const read = (file) => readFileSync(new URL(file, import.meta.url), 'utf8')
const raw = read('../../examples/c5b/dashboard.json')
const published = JSON.parse(raw)
const actual = await readHistorical(raw)
const preview = read('../.generated/validation-preview.json')
const setting = (c) => ({ ...c, sizing: 'ATR' })
const primary = actual.scenario(reference)

test('D8 · the build keeps the exact approved publication and excludes synthetic and sealed sources', async () => {
  const digest = createHash('sha256').update(raw).digest('hex')
  assert.ok(read('../../examples/c5b/README.md').includes(digest))
  assert.equal(read('../.generated/c5b.json'), raw)
  assert.equal(actual.historical, true)
  assert.equal(parsePreview(JSON.parse(preview)).historical, false)
  assert.throws(() => parsePreview(published))
  await assert.rejects(readHistorical(preview))
  await assert.rejects(readHistorical(raw + ' '), /approved publication/)
  assert.equal(actual.scenarios.size, 24)
  assert.deepEqual(published.period, ['2022-01-01', '2023-12-31'])
  assert.deepEqual(actual.months, published.months)
  assert.deepEqual(actual.limitations, published.limitations)
  assert.equal(actual.audit.starting_nav, 100)
  assert.equal(actual.audit.calendar, undefined)
  assert.equal(actual.audit.primary_nav, undefined)
})

test('D8 · all 120 books, 2,880 month pairs, risk fields, costs and exposures reconcile by label', () => {
  let months = 0
  for (const book of published.books) {
    const b = actual.scenario(book).books[book.arm]
    for (const field of Object.keys(b))
      assert.deepEqual(b[field], book[field], field + ' ' + key(book) + ' ' + book.arm)
    assert.equal(b.status, 'partial_marks')
    assert.ok(b.halt && b.stale_days > 0)
    assert.equal(b.nav, undefined)
    assert.equal(b.halt_skip, book.decisions.halt_skip)
    assert.ok(Math.abs(b.gross - b.fees - b.slippage - (b.end_nav - 100)) < 3e-9)
    months += b.monthly_return.length
  }
  assert.equal(months, 2880)
  assert.deepEqual(actual.audit.calendar_counts.target_sessions, published.sessions)
  for (const k of [
    'scheduled',
    'rejected_boundary',
    'max_opening_opportunities',
    'sessions',
    'in_bounds',
  ])
    assert.equal(actual.audit[k], published[k])
  assert.equal(
    actual.audit.calendar_counts.target_unobserved_count,
    published.calendar_counts.target_unobserved_count,
  )
  for (const minimum of ['60', '58']) {
    const c = actual.audit.coverage[minimum],
      source = published.coverage[minimum]
    for (const k of Object.keys(c).filter((k) => k !== 'matched')) assert.deepEqual(c[k], source[k])
    for (const t of ['09:20', '09:25'])
      for (const field of ['complete', 'missing'])
        assert.equal(c.matched[t][field], source.matched[t][field])
  }
})

test('D8 · each comparison preserves original units, uncertainty, support and first-halt attribution', () => {
  for (const row of published.comparisons) {
    const s = actual.scenario(setting(row))
    const [a, b] = row.pair.split('-')
    assert.ok(Math.abs(row.lift_pp - (s.books[a].end_nav - s.books[b].end_nav)) < 3e-9)
    if (row.pair === 'WG-W0') {
      assert.equal(s.lift, row.lift_pp)
      assert.equal(s.profitableImprovement, row.profitable_improvement)
      for (const field of Object.keys(s.split)) assert.deepEqual(s.split[field], row.halt[field])
      assert.ok(Math.abs(s.lift - s.split.through_pp - s.split.after_pp) < 3e-9)
    }
    if (row.pair === 'WG-M') assert.equal(s.momentumLift, row.lift_pp)
    const ci = actual.intervals.get(key(s.setting) + '/' + row.pair)
    if (!exported(s.setting)) {
      assert.equal(ci, undefined)
      continue
    }
    for (const k of ['mean_bp', 'possible', 'usable', 'nonzero']) assert.equal(ci[k], row.daily[k])
    for (const k of [5, 20, 40]) assert.deepEqual(ci.hac[k], row.daily.hac[k])
    assert.deepEqual(ci.bootstrap, row.daily.bootstrap)
  }
  assert.equal(actual.intervals.size, 10)
  const bounds = actual.intervals.get(key(reference) + '/WG-W0').hac[20].ci95_bp
  assert.ok(bounds[0] < 0 && bounds[1] > 0)
})

test('D8 · every lead is relative, profitability and fee sensitivity count absolute WG returns', () => {
  const rows = [...actual.scenarios.values()]
  for (const [vs, stat] of [
    ['W0', actual.summary],
    ['M', actual.momentum],
  ]) {
    const leads = rows.filter((s) => s.books.WG.net_return > s.books[vs].net_return)
    assert.equal(leads.length, stat.positive_lift.positive)
    assert.equal(leads.length, 24)
    for (const [k, v] of Object.entries(stat))
      for (const field of Object.keys(v))
        assert.deepEqual(v[field], published.robustness['WG-' + vs][k][field])
  }
  assert.equal(rows.filter((s) => s.books.WG.net_return > 0).length, 11)
  assert.equal(rows.filter((s) => s.books.WG.net_return < 0).length, 13)
  assert.deepEqual(
    [20, 40].map((f) => rows.filter((s) => s.setting.fee_bp === f && s.books.WG.net_return > 0).length),
    [10, 1],
  )
  assert.equal(primary.lift, 4.379382039)
  assert.equal(primary.momentumLift, 4.742343038)
  assert.equal(primary.split.trigger, '2023-01-30')
  assert.equal(primary.books.WG.halt, '2023-02-13')
  assert.equal(primary.books.WG.net_return, 0.02645226)
})

const changes = {
  'unexpected schema': (d) => (d.schema = 'fortitude.c5b.validation.v2'),
  'wrong source': (d) => (d.evidence = 'synthetic'),
  'other period': (d) => (d.period[1] = '2024-01-01'),
  'reserved block': (d) => (d.block = 'reserved'),
  'unknown revision': (d) => (d.engine_revision = 'other'),
  'wrong fee unit': (d) => (d.units.costs = 'round trip'),
  'different primary': (d) => (d.primary.minimum = 58),
  'missing book': (d) => d.books.pop(),
  'forged halt split': (d) => (d.comparisons[0].halt.after_pp += 0.01),
  'inconsistent monthly cash': (d) => (d.books[0].monthly_return[0] = 0.01),
  'unsupported daily path': (d) => (d.books[0].nav = [100]),
  'forged headline': (d) => d.robustness['WG-W0'].left_profitable.positive++,
  'unreviewed change to a valid number': (d) => (d.books[0].sharpe += 0.01),
  'missing confidence support': (d) => delete d.comparisons[0].daily.hac[20],
}
for (const [name, mutate] of Object.entries(changes)) {
  test('D8 · rejects ' + name, async () => {
    const doc = JSON.parse(raw)
    mutate(doc)
    await assert.rejects(readHistorical(JSON.stringify(doc)))
  })
}
