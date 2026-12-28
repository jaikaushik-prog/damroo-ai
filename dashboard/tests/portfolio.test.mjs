import { readFileSync } from 'node:fs'
import assert from 'node:assert/strict'
import test from 'node:test'
import { parseAggregate, confirmedDrawdown } from '../src/evidence/portfolio.ts'
import { primary, active } from '../src/evidence/settings.ts'
import { publishedPortfolio } from '../scripts/portfolio.mjs'
const read = (file) => readFileSync(new URL('../../' + file, import.meta.url), 'utf8')
const raw = read('examples/c3c/aggregate.json')
const report = JSON.parse(raw)
const published = parseAggregate(report)
const value = (row, col) => row[report.columns.indexOf(col)]
const keys = ['minimum', 'execution', 'fee_bp', 'slippage_bp', 'sizing']
const setting = (row) => Object.fromEntries(keys.map((k) => [k, value(row, k)]))
const equalFields = (obj, row, cols) => cols.forEach((c, i) => assert.deepEqual(obj[c], row[i], c))
test('C3C · published source, calendar, coverage and independent dimensions', () => {
  assert.deepEqual(publishedPortfolio(raw), report)
  for (const field of ['audit', 'calendar', 'months', 'scope'])
    assert.deepEqual(published[field], report[field])
  assert.equal(published.start, report.starting_nav)
  const config = JSON.parse(read('config/c3c.json'))
  const all = []
  for (const minimum of config.minimum)
    for (const execution of config.execution)
      for (const sizing of config.sizing)
        for (const fee_bp of config.fee_bp)
          for (const slippage_bp of config.slippage_bp) {
            const s = { minimum, execution, fee_bp, slippage_bp, sizing }
            const result = published.scenario(s)
            assert.deepEqual(result.setting, s)
            assert.deepEqual(
              Object.keys(result.books).sort(),
              [...config.arms, ...(sizing === 'EW' ? [config.context] : [])].sort(),
            )
            all.push(...Object.values(result.books))
          }
  assert.equal(all.length, 552)
  assert.equal(new Set(all).size, 552)
  assert.equal(published.scenarios.size, 48)
  assert.equal(active.length, 11)
  assert.throws(() => published.scenario({ ...primary, slippage_bp: 1 }), /No published setting/)
})
test('C3C · every metric, all monthly cells and nulls for all 552 books match their publication index', () => {
  report.books.forEach((row, i) => {
    const arm = value(row, 'arm')
    const b = published.scenario(setting(row)).books[arm]
    assert.equal(b.index, i)
    equalFields(b, row, report.columns)
    assert.deepEqual(b.monthly, report.monthly[i])
    assert.deepEqual(b.nav, report.primary_nav[i] ?? null)
    if (!(i in report.primary_nav)) assert.equal(b.drawdown, null)
  })
})
test('C3C · all 48 net differences use published percentage points and all 22 independent cohort summaries stay separate', () => {
  for (const row of report.differences) {
    const s = Object.fromEntries(keys.map((k) => [k, row[report.comparison_columns.indexOf(k)]]))
    equalFields(published.scenario(s).difference, row, report.comparison_columns)
  }
  report.endpoints.forEach((row, i) => equalFields(published.endpoints[i], row, report.endpoint_columns))
})
test('C3C · all eight daily paths use confirmed peaks, dates and gaps only', () => {
  for (const [i, nav] of Object.entries(report.primary_nav)) {
    const b = published.records[i]
    const confirmed = nav.filter((v) => v !== null)
    assert.equal(nav.length - confirmed.length, b.stale_days)
    assert.equal(b.nav.at(-1), b.end_nav)
    for (const [j, v] of nav.entries()) {
      if (v === null) assert.equal(b.drawdown[j], null)
      else {
        const peak = Math.max(report.starting_nav, ...nav.slice(0, j + 1).filter(Number.isFinite))
        assert.equal(b.drawdown[j], v / peak - 1)
      }
    }
    assert.equal(published.calendar[b.drawdown.findIndex((v) => v !== null && v <= -0.08)], b.halt)
    assert.ok(Math.abs(Math.min(...b.drawdown.filter(Number.isFinite)) - b.max_drawdown) < 1e-8)
  }
  assert.deepEqual(confirmedDrawdown([100, 105, null, 98], 100), [0, 0, null, 98 / 105 - 1])
})
test('C3C · the primary loss, halt, stale marks and O3 sensitivity agree with the reviewed interpretation', () => {
  const { F, O3 } = published.scenario(primary).books
  const other = published.scenario({ ...primary, minimum: 58 }).books.O3
  assert.deepEqual(
    [
      F.net_return,
      F.halt,
      F.stop_overruns,
      F.loss_breaches,
      F.halt_skip,
      F.stale_days,
      F.target_months,
      F.measured_months,
    ],
    [-0.08482431, '2018-09-24', 27, 18, 65, 4, 2, 65],
  )
  assert.deepEqual(
    F.nav.flatMap((v, i) => (v === null ? [report.calendar[i]] : [])),
    ['2017-06-27', '2017-10-06', '2018-01-15', '2018-04-26'],
  )
  assert.deepEqual(
    [O3.halt, (100 * O3.net_return).toFixed(2), other.halt, (100 * other.net_return).toFixed(2)],
    [null, '31.19', '2017-09-22', '-7.79'],
  )
  const full = published.records.filter((b) => b.arm === 'F')
  assert.equal(full.filter((b) => b.halt && b.net_return < 0).length, 48)
  const narrative = read('Fortitude-C3C.md')
  for (const phrase of [
    'F lost 8.48%',
    'All 48 F books lost money and halted',
    '27 June and 6 October 2017',
    '−7.79% under 58/60',
  ])
    assert.ok(narrative.includes(phrase))
})
test('C3C · keys follow column names, not fixed offsets', () => {
  const shuffled = structuredClone(report)
  shuffled.columns.reverse()
  shuffled.books.forEach((row) => row.reverse())
  assert.deepEqual(parseAggregate(shuffled).scenario(primary), published.scenario(primary))
})
for (const [title, damage] of [
  ['unsupported schema', (r) => (r.schema = 'fortitude.c3c.aggregate.v2')],
  ['incomplete publication', (r) => r.books.pop()],
  ['extra field', (r) => (r.raw = [])],
  ['incorrect starting units', (r) => (r.starting_nav = 1000000)],
  ['duplicate column', (r) => (r.columns[4] = r.columns[1])],
  ['unknown cost', (r) => (r.books[0][2] = 21)],
  ['duplicate book', (r) => (r.books[0] = r.books[1])],
  ['invalid percentages', (r) => (r.books[0][7] *= 100)],
  ['unexpected null at a confirmed month end', (r) => (r.monthly[0][1] = null)],
  ['wrong monthly order', (r) => r.months.reverse()],
  ['missing path', (r) => delete r.primary_nav['3']],
  ['extra path', (r) => (r.primary_nav['1'] = r.primary_nav['0'])],
  ['missing NAV overwritten', (r) => (r.primary_nav['3'][r.calendar.indexOf('2017-06-27')] = 100)],
  ['calendar swap', (r) => r.calendar.reverse()],
  ['wrong percentage-point scale', (r) => (r.differences[0][5] /= 100)],
  ['gate totals', (r) => r.audit.coverage['60'].gates.ADMIT++],
  ['duplicate scenario', (r) => (r.differences[2] = r.differences[1])],
  ['cohort coverage', (r) => r.endpoints[0][2]++],
])
  test('C3C rejects ' + title, () => {
    const broken = structuredClone(report)
    damage(broken)
    assert.throws(() => parseAggregate(broken), /C3C aggregate/)
  })
test('C3C · build rejects an unreviewed but structurally valid change', () => {
  const copy = structuredClone(report)
  copy.books[1][report.columns.indexOf('fees')] += 0.0001
  assert.throws(() => publishedPortfolio(JSON.stringify(copy)), /reviewed 51b166a/)
})
