import { readFileSync } from 'node:fs'
import assert from 'node:assert/strict'
import test from 'node:test'
import { votes, comparisons, coverage, afterHaltPp, afterHaltShare } from '../src/evidence/weighting.ts'
import { minima, primary } from '../src/evidence/settings.ts'
import { parseAggregate } from '../src/evidence/portfolio.ts'

const read = (file) =>
  readFileSync(new URL('../../' + file, import.meta.url), 'utf8').replaceAll('\r', '')
const original = parseAggregate(JSON.parse(read('examples/c3c/aggregate.json')))
const r4c = read('r4c/evidence.md')
const r4d = read('r4d/evidence.md')
const rounded = (v, decimals = 2) => +v.toFixed(decimals)

function row(report, heading, prefix) {
  const table = report.split('### ' + heading + '\n')[1].split('\n### ')[0]
  const lines = table.split('\n').filter((l) => l.startsWith('| ' + prefix + ' |'))
  assert.equal(lines.length, 1, heading + ' · ' + prefix)
  return lines[0].slice(2, -2).split(' | ')
}

test('R4C · coefficient display preserves the original F baseline and fixed group votes', () => {
  const paper = read('Fortitude-R4C.md')
  assert.ok(paper.includes('W0 is the original F with four equal votes'))
  assert.deepEqual(votes.W0, [1, 1, 1, 1])
  assert.ok(paper.includes('integer coefficients **' + votes.WG.join(', ') + '**'))
})

for (const n of minima) {
  const policy = r4c.split('## ' + n + '/60\n')[1].split('\n## ')[0]
  const data = comparisons[n]
  test('R4C · ' + n + '/60 portfolio rows, halt dates and spread at 09:20, ATR, 20/0 bp', () => {
    for (const method of ['W0', 'WG']) {
      const r = row(policy, 'Independent ATR books', '09:20 | 20 | 0 | ' + method)
      assert.deepEqual(data[method], {
        netPct: +r[7],
        drawdownPct: +r[9],
        sharpe: +r[12],
        halt: r[14] === 'none' ? null : r[14],
      })
    }
    const f = original.scenario({ ...primary, minimum: n }).books.F
    assert.equal(data.W0.netPct, rounded(100 * f.net_return))
    assert.equal(data.W0.drawdownPct, rounded(100 * f.max_drawdown))
    assert.equal(data.W0.halt, f.halt)
    const spread = row(policy, 'WG minus each comparator', '09:20 | 20 | 0 | W0')
    assert.equal(data.spreadPp, +spread[8])
    const adjusted = row(policy, 'P03 adjustment in daily bp', 'W0 | MG')
    assert.deepEqual(data.adjustedDailyHacBp, JSON.parse(adjusted[7]))
  })

  test('R4D · ' + n + '/60 selection uses the paired five-session endpoint', () => {
    const lift = row(r4d, 'Choice uncertainty and influence', 'Net lift | Common | ' + n)
    assert.equal(coverage.matchedDates, +lift[3])
    assert.equal(data.liftBp, +lift[4])
    assert.deepEqual(data.liftHacBp, JSON.parse(lift[7]))
    const common = row(r4d, 'Stock choices on common and additional dates', 'Net lift | Common')
    assert.equal(data.liftBp, +common[n === 60 ? 3 : 4])
    assert.equal(coverage.matchedDates, +common[2])
    const pooled = row(r4d, 'Difference in pooled means', 'Net lift')
    if (n === 58) assert.notEqual(data.liftBp, +pooled[5])
    for (const [lo, hi] of [data.liftHacBp, data.adjustedDailyHacBp]) assert.ok(lo < 0 && hi > 0)
  })

  test('R4D · ' + n + '/60 common halt threshold, prior NAV and confirmed trigger close', () => {
    const risk = row(r4d, 'Confirmed risk state', n + ' | 58 trigger')
    const decision = row(r4d, 'Decision close that triggered the halt', String(n))
    assert.equal(comparisons[58].WG.halt, risk[2])
    assert.equal(coverage.haltLine, +risk[5])
    assert.deepEqual(coverage.atHalt[n], { before: +decision[1], close: +decision[4] })
    assert.equal(coverage.atHalt[n].close, +risk[6])
    assert.equal(coverage.atHalt[n].close < coverage.haltLine, n === 58)
    assert.equal(coverage.liquidation, row(r4d, 'Confirmed risk state', n + ' | 58 flat')[2])
  })
}

test('R4D · both extra investments lost money before the halt and later admissions stayed uninvested', () => {
  const panels = (phase) => row(r4d, 'Scheduled panels and simple gate', phase)
  const losses = row(r4d, 'Concentration of losses through the trigger', '58 | Start | Extra | Cohort')
  assert.equal(+losses[4], coverage.extraInvestments)
  assert.equal(+losses[5], coverage.extraInvestments)
  assert.equal(+panels('Through | 56 | 1 | Extra')[8], coverage.extraInvestments)
  assert.equal(+panels('After | 210 | 3 | Extra')[8], 17)
  const investments = row(r4d, 'Wealth difference on the actual paths', 'Flat to end')
  assert.equal(+investments[11], 0)
})

test('R4D · shared admissions, additional investments and the offset on common cohorts', () => {
  const orders = row(r4d, 'Membership and WG decisions on common dates', 'Through | Admit')
  assert.deepEqual(orders.slice(2, 6).map(Number), Array(4).fill(coverage.identicalAdmissions))
  const cohort = (prefix) => row(r4d, 'Cohort attribution through the trigger', prefix)
  const extra = cohort('58 | Start | Extra')
  assert.equal(coverage.extraInvestments, +extra[3])
  assert.equal(coverage.extraNetNav, +extra[9])
  const offset = +cohort('58 | Start | Same set')[9] - +cohort('60 | Start | Same set')[9]
  assert.equal(coverage.commonOffsetNav, rounded(offset, 4))
  // Published constituent amounts were rounded independently.
  assert.equal(rounded(-coverage.extraNetNav - offset), rounded(coverage.throughHaltPp))
  assert.ok(read('Fortitude-R4D.md').includes('**0.1042 better**'))
})

test('R4D · gap timing compares WG across policies and includes liquidation after the halt', () => {
  const period = (p) => row(r4d, 'Wealth difference on the actual paths', p)
  const later = period('Flat to end')
  const total = period('Total')
  assert.equal(coverage.throughHaltPp, +period('Start to trigger')[12])
  assert.equal(coverage.liquidationPp, +period('Trigger to flat')[12])
  assert.equal(coverage.afterLiquidationPp, +later[12])
  assert.equal(coverage.terminalPp, +total[12])
  assert.equal(rounded(+total[4]), comparisons[60].WG.netPct)
  assert.equal(rounded(+total[9]), comparisons[58].WG.netPct)
  assert.deepEqual([+later[6], +later[11], +later[9]], [coverage.laterStrictInvestments, 0, 0])
  assert.equal(rounded(coverage.terminalPp), 33.47)
  assert.equal(rounded(afterHaltPp), 30.11)
  assert.equal(Math.round(100 * afterHaltShare), 90)
  assert.ok(Math.abs(afterHaltPp + coverage.throughHaltPp - coverage.terminalPp) < 0.0002)
})
