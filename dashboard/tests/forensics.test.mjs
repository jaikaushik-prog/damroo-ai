import { readFileSync } from 'node:fs'
import test from 'node:test'
import assert from 'node:assert/strict'
import { strictLoss, withoutHalt, lastSale } from '../src/evidence/forensics.ts'
import { primary, tracked, minima } from '../src/evidence/settings.ts'
import { parseAggregate } from '../src/evidence/portfolio.ts'
const read = (file) =>
  readFileSync(new URL('../../' + file, import.meta.url), 'utf8').replaceAll('\r', '')
const paper = read('r4a/evidence.md')
const audit = read('review_tests/A3E-verification.md')
const data = parseAggregate(JSON.parse(read('examples/c3c/aggregate.json')))
const { F, B, O4 } = data.scenario(primary).books
function row(rule, title, start) {
  const table = paper
    .split('## ' + rule + '/60\n')[1]
    .split('### ' + title + '\n')[1]
    .split('\n### ')[0]
  const line = table.split('\n').find((s) => s.startsWith('| ' + start + ' |'))
  assert.ok(line, title + ' ' + start)
  return line.slice(2, -2).split(' | ')
}
const rounded = (n, d = 2) => Number(n.toFixed(d))
test('R4A · strict loss reconciles only gross price and fees, including signed costs', () => {
  const r = row(60, 'Actual-fill reconciliation', 'P F')
  const { grossNav, feeNav, netNav } = strictLoss
  assert.deepEqual([grossNav, -feeNav, 0, netNav], r.slice(3, 7).map(Number))
  assert.equal(rounded(grossNav + feeNav, 4), netNav)
  assert.equal(rounded(-F.fees, 4), feeNav)
  assert.equal(rounded(F.end_nav - data.start, 4), netNav)
  assert.equal(rounded((feeNav / netNav) * 100, 1), 45.3)
})
test('R4A · monthly loss pool, trigger and admitted cohorts agree with the original book', () => {
  const r = row(60, 'Loss concentration', 'P F | Month')
  const t = row(60, 'Change after disabling the halt', 'F')
  const s = strictLoss
  assert.deepEqual([s.losingMonths, s.month, s.monthNav, s.sharePct], [+r[3], r[5], +r[6], +r[7]])
  const nav = F.nav[data.calendar.indexOf(F.halt)]
  assert.deepEqual([F.halt, s.atTrigger, s.afterTrigger], [t[1], +t[2], +t[3]])
  assert.equal(rounded(nav), s.atTrigger)
  assert.equal(rounded(F.end_nav - nav), s.afterTrigger)
  assert.equal(F.halt_skip, 65)
  assert.equal(data.audit.coverage[60].gates.ADMIT, 89)
  assert.equal(F.halt_skip + F.ordered_cohorts, 89)
  assert.match(read('Fortitude-R4A.md'), /Of 89 strict simple admits, 65 came after the halt/)
})
for (const minimum of minima)
  for (const arm of tracked) {
    test('R4A · both reported endpoints, drawdowns and exposure ' + minimum + ' ' + arm, () => {
      const book = data.scenario({ ...primary, minimum }).books[arm]
      const p = row(minimum, 'Portfolio outcomes', 'P ' + arm)
      const d = row(minimum, 'Portfolio outcomes', 'D ' + arm)
      const diff = row(minimum, 'Change after disabling the halt', arm)
      assert.deepEqual(
        [book.net_return, book.max_drawdown, book.mean_exposure].map((n) => rounded(100 * n)),
        p.slice(1, 4).map(Number),
      )
      assert.equal(book.halt, p.at(-1))
      assert.deepEqual(withoutHalt[minimum][arm], {
        returnPct: +d[1],
        drawdownPct: +d[2],
        exposurePct: +d[3],
        changePp: +diff[5],
      })
    })
  }
test('A3E · B liquidation date differs from trigger and reverses terminal comparison', () => {
  const i = data.calendar.indexOf(lastSale.date)
  assert.equal(B.halt, '2017-09-27')
  assert.equal(lastSale.date, '2017-09-28')
  assert.equal(rounded(F.nav[i] - B.nav[i]), lastSale.leadPp)
  assert.ok(B.nav.slice(i).every((x) => x === B.end_nav))
  assert.ok(F.end_nav < B.end_nav)
  assert.ok(audit.includes('0.92 points ahead** when B finished selling on 28 September 2017'))
})
test('A3E · O4 timing reversal and unequal cohort samples', () => {
  const later = data.scenario({ ...primary, execution: '09:25' }).books.O4
  assert.deepEqual(
    [O4, later].map((b) => rounded(b.net_return * 100)),
    [-8.07, 34.34],
  )
  assert.equal(later.halt, null)
  assert.ok(audit.includes('−8.07% at 09:20 and +34.34% at 09:25'))
  for (const r of data.endpoints.filter((r) => r.minimum === 60 && [...tracked, 'MG'].includes(r.arm)))
    assert.deepEqual([r.complete, r.eligible], ['M', 'U'].includes(r.arm) ? [106, 115] : [82, 89])
})
