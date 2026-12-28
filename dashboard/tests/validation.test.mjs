import { readFileSync } from 'node:fs'
import assert from 'node:assert/strict'
import test from 'node:test'
import { parsePreview } from '../src/evidence/validation.ts'
import { arms, pairs, reference } from '../src/evidence/validationSettings.ts'
import { key, exported } from '../src/evidence/settings.ts'

const raw = readFileSync(new URL('../.generated/validation-preview.json', import.meta.url), 'utf8')
const a = JSON.parse(raw)
const data = parsePreview(a)
const ref = data.scenario(reference)

test('D7 · the synthetic projection follows the public C5B field names, units and primary comparison', () => {
  const source = readFileSync(new URL('../../c5b/evidence.py', import.meta.url), 'utf8')
  assert.ok(source.includes('schema="' + a.schema + '"'))
  assert.equal(a.evidence, 'synthetic')
  assert.equal(a.block, 'alpha')
  assert.deepEqual(a.period, ['2001-01-01', '2002-12-31'])
  for (const [k, v] of Object.entries(a.units)) assert.ok(source.includes(k + '="' + v + '"'))
  assert.deepEqual(arms, ['W0', 'WG', 'B', 'M', 'MG'])
  assert.deepEqual(a.primary, { ...reference, pair: 'WG-W0' })
  assert.deepEqual(reference, {
    minimum: 60,
    execution: '09:20',
    fee_bp: 20,
    slippage_bp: 0,
    sizing: 'ATR',
  })
  assert.equal(data.scenarios.size, 24)
  assert.deepEqual(data.months, a.months)
  assert.equal(data.months.length, 24)
  assert.equal(data.sessions, a.sessions)
  assert.equal(a.primary_nav, undefined)
  assert.equal(a.calendar, undefined)
})
test('D7 · all 120 synthetic books, 2,880 monthly readings and costs match the source by key', () => {
  const reordered = parsePreview({
    ...a,
    books: a.books.toReversed(),
    comparisons: a.comparisons.toReversed(),
  })
  for (const row of a.books) {
    const b = data.scenario(row).books[row.arm]
    for (const field of Object.keys(b)) assert.deepEqual(b[field], row[field], field + ' ' + key(row))
    assert.deepEqual(b, reordered.scenario(row).books[row.arm])
    assert.equal(b.nav, undefined)
  }
  assert.equal(ref.books.B.monthly_return[4], null)
  assert.equal(ref.books.B.monthly_return[5], null)
  assert.equal(ref.books.M.monthly_return.at(-1), 0)
  assert.ok(ref.books.M.halt)
})
test('D7 · sign and halt attribution agree with the diagnostic pairs, including leads while losing', () => {
  const rows = a.comparisons.filter((r) => r.pair === 'WG-W0')
  for (const row of rows) {
    const s = data.scenario({ ...row, sizing: 'ATR' })
    assert.equal(s.lift, row.lift_pp)
    assert.equal(s.profitableImprovement, row.profitable_improvement)
    for (const field of ['trigger', 'first', 'through_pp', 'after_pp', 'later_sessions'])
      assert.equal(s.split[field], row.halt[field])
  }
  assert.ok(rows.some((r) => r.lift_pp > 0 && !r.profitable_improvement))
  assert.ok(rows.some((r) => r.profitable_improvement))
  assert.ok(rows.some((r) => r.lift_pp < 0))
})
test('D7 · all HAC and block bounds stay on the two reference settings with adjacent paired support', () => {
  assert.equal(data.intervals.size, 2 * pairs.length)
  for (const row of a.comparisons) {
    const s = { ...row, sizing: 'ATR' }
    const actual = data.intervals.get(key(s) + '/' + row.pair)
    if (!exported(s)) {
      assert.equal(actual, undefined)
      continue
    }
    for (const k of ['possible', 'usable', 'nonzero', 'mean_bp']) assert.equal(actual[k], row.daily[k])
    for (const lag of [5, 20, 40]) assert.deepEqual(actual.hac[lag].ci95_bp, row.daily.hac[lag].ci95_bp)
    assert.deepEqual(actual.bootstrap.ci95_bp, row.daily.bootstrap.ci95_bp)
    assert.equal(actual.usable, actual.possible - (row.pair.endsWith('-B') ? 4 : 0))
  }
})
test('D7 · eligibility, missing inputs, intentional blocks and endpoint coverage are separate', () => {
  for (const m of [60, 58]) {
    const c = data.audit.coverage[m]
    const src = a.coverage[m]
    for (const field of [
      'in_bounds',
      'panels',
      'gates',
      'added',
      'changed_sets',
      'reordered_only',
      'wg_slots',
    ])
      assert.deepEqual(c[field], src[field])
    assert.ok(
      c.gates.MISSING_CURRENT_MARKET && c.gates.DISCRETIONARY_BLOCK && c.gates.INSUFFICIENT_HISTORY,
    )
    for (const t of ['09:20', '09:25']) {
      assert.equal(c.matched[t].complete, src.matched[t].complete)
      assert.equal(c.matched[t].missing, src.matched[t].missing)
    }
  }
})

test('D7 · unresolved terminal holdings suppress final comparisons without dropping monthly evidence', () => {
  const copy = JSON.parse(raw)
  const book = copy.books.find((b) => b.arm === 'WG' && key(b) === key(reference))
  Object.assign(book, { unresolved: 1, status: 'unresolved', net_return: null, gross: null })
  for (const r of copy.comparisons) {
    if (key({ ...r, sizing: 'ATR' }) === key(reference) && r.pair.startsWith('WG-')) {
      Object.assign(r, {
        left_pct: null,
        lift_pp: null,
        profitable_improvement: null,
        status: 'unavailable',
      })
      Object.assign(r.halt, { through_pp: null, after_pp: null })
    }
  }
  const s = parsePreview(copy).scenario(reference)
  assert.equal(s.lift, null)
  assert.equal(s.profitableImprovement, null)
  assert.equal(s.books.WG.monthly_return.length, 24)
})

const primaryDaily = (doc) =>
  doc.comparisons.find((r) => r.pair === 'WG-W0' && r.minimum === 60 && r.daily.hac).daily
test('D7 · failed bootstrap support stays unavailable while HAC stays visible', () => {
  const copy = JSON.parse(raw)
  Object.assign(primaryDaily(copy).bootstrap, { valid: 1880, status: 'unavailable', ci95_bp: null })
  const result = parsePreview(copy).intervals.get(key(reference) + '/WG-W0')
  assert.equal(result.bootstrap.ci95_bp, null)
  assert.equal(result.hac[20].status, 'available')
})
const invalid = {
  'false profit despite lead': (d) => {
    const row = d.comparisons.find((r) => r.lift_pp > 0 && r.left_pct < 0)
    row.profitable_improvement = true
  },
  'missing comparisons': (d) => delete d.comparisons,
  'unsupported schema': (d) => (d.schema = 'fortitude.c5b.validation.v2'),
  'historical aggregate': (d) => (d.evidence = 'historical_simulation'),
  'unreviewed validation block': (d) => (d.block = 'validation'),
  'reserved block': (d) => (d.block = 'reserved'),
  'reserved period': (d) => (d.period = ['2024-01-01', '2025-08-26']),
  'shifted months': (d) => d.months.reverse(),
  'altered WG weights': (d) => (d.coefficients.WG[3] = 2),
  'wrong primary': (d) => (d.primary.minimum = 58),
  'missing strategy': (d) => d.books.pop(),
  'duplicate book': (d) => (d.books[1] = d.books[0]),
  'bad fee units': (d) => (d.books[0].fee_bp = 0.002),
  'wrong return units': (d) => (d.units.rates = 'percent'),
  'bad NAV units': (d) => (d.books[0].net_return *= 100),
  'bad cost units': (d) => (d.books[0].fees *= 100),
  'return on an unmarked month': (d) => (d.books[1].monthly_return[4] = 0),
  'altered monthly attainment': (d) => d.books[0].target_months++,
  'unsupported paths': (d) => (d.primary_nav = { 0: [100] }),
  'unexpected raw marks': (d) => (d.books[0].nav = [100]),
  'unresolved profit': (d) => (d.books[0].unresolved = 1),
  'false halt': (d) => (d.comparisons[0].halt.trigger = d.months[0] + '-01'),
  'incorrect exposure units': (d) => (d.books[0].mean_exposure = 33),
  'double-counted admissions': (d) => d.coverage['60'].gates.ADMIT++,
  'inconsistent coverage': (d) => d.coverage['58'].matched['09:20'].complete++,
  'wrong paired comparison': (d) => d.comparisons[0].lift_pp++,
  'duplicate diagnostic': (d) => (d.comparisons[1] = d.comparisons[0]),
  'unsupported interval': (d) => (primaryDaily(d).hac[20].ci95_bp[1] += 100),
  'mismatched sample': (d) => primaryDaily(d).usable--,
  'inadequate resamples': (d) => (primaryDaily(d).bootstrap.valid = 1899),
  'interval on a cost stress': (d) =>
    (d.comparisons.find((r) => r.fee_bp === 40).daily = primaryDaily(d)),
}
for (const [name, change] of Object.entries(invalid)) {
  test('D7 · rejects ' + name, () => {
    const doc = JSON.parse(raw)
    change(doc)
    assert.throws(() => parsePreview(doc))
  })
}
