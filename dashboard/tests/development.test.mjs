import test from 'node:test'
import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import { study, policies, findings, ranks, composition, verdicts } from '../src/evidence/development.ts'
import { portfolioResults, reserved } from '../src/evidence/portfolio.ts'

const doc = (file) =>
  readFileSync(new URL('../../' + file, import.meta.url), 'utf8')
    .replaceAll('\r', '')
    .replaceAll('−', '-')
const detail = doc('r3b/evidence.md')
const report = doc('Fortitude-R3B.md')
const readiness = doc('Fortitude-C3B.md')

// Select by header and first column. In particular, "full M" also appears
// in a separate table of quintile spreads with a different scale.
function row(section, header, key) {
  const tables = section.split('\n\n').filter((t) => t.startsWith('| ' + header + ' |'))
  assert.ok(tables.length, 'missing ' + header)
  const entries = tables
    .flatMap((t) => t.split('\n').slice(2))
    .map((line) =>
      line
        .split('|')
        .slice(1, -1)
        .map((s) => s.trim()),
    )
  const picked = entries.filter((r) => r[0] === key)
  assert.equal(picked.length, 1, header + ' / ' + key)
  return picked[0].slice(1)
}
const readEstimate = (line, ic = false) => ({
  mean: Number(line[ic ? 2 : 1]),
  HAC: JSON.parse(line.at(-2)),
  Block: JSON.parse(line.at(-1)),
})

for (const [i, policy] of policies.entries()) {
  const source = detail.split(/^## (?:60|58)\/60 [^\n]+$/m)[i + 1]
  const choices = source.split('### Label support')[0]
  const gate = source.split('### Simple F5 conditional evidence')[1].split('### HAC')[0]
  const p = findings[policy]
  const min = policy.slice(0, 2)
  test(policy + ' · coverage splits before market requirements', () => {
    const [, four, current, history] = row(detail, 'F1 minimum', min)
    assert.deepEqual([p.four, p.current, p.history], [four, current, history].map(Number))
    const [planned, measured, mean, median, positive, hac, block] = row(
      report,
      'F1 policy',
      policy + (i ? ' sensitivity' : ' primary'),
    )
    assert.equal(p.planned, Number(planned))
    assert.equal(p.measured, Number(measured))
    assert.equal(p.median, Number(median))
    assert.equal(p.positive + '/' + p.measured, positive)
    assert.deepEqual(p.spreads.FB, {
      mean: Number(mean),
      HAC: JSON.parse(hac),
      Block: JSON.parse(block),
    })
    assert.equal(p.planned, p.four - Number(row(detail, 'F1 minimum', min).at(-1)))
    assert.equal(p.measurableGate, Number(row(gate, 'Condition', 'Simple available')[1]))
    assert.ok(p.measured > p.history)
    const [eligible, observed] = row(source, 'Population', 'full')
    assert.deepEqual(p.endpoints, { eligible: Number(eligible), observed: Number(observed) })
  })
  test(policy + ' · comparable five-session levels and spreads retain matched dates', () => {
    for (const [name, values] of Object.entries({ ...p.baskets, ...p.spreads })) {
      const series = name.length === 1 ? name + ' per ten' : name[0] + ' minus ' + name[1]
      const line = row(choices, 'Series', series + ', common complete')
      assert.equal(+line[0], p.measured)
      assert.deepEqual(values, readEstimate(line), name)
    }
    assert.deepEqual(p.spreads.FB, readEstimate(row(choices, 'Series', 'F minus B per K')))
    const summary = row(
      report,
      'Same dates with all three baskets observable',
      policy + ', ' + p.measured + ' dates',
    )
    assert.deepEqual(
      summary.map(Number),
      [p.baskets.F, p.baskets.B, p.baskets.M, p.spreads.FB, p.spreads.FM, p.spreads.BM].map(
        (v) => v.mean,
      ),
    )
  })
  test(policy + ' · full and shortlist Spearman IC and both intervals', () => {
    for (const key of ranks)
      for (const scope of ['full', 'shortlist']) {
        if (key === 'F1' && scope === 'shortlist') {
          assert.equal(p.shortlist.F1, null)
          assert.equal(row(report, 'Ranking', 'F1')[i + 2], 'Screen')
          continue
        }
        const line = row(source, 'IC', (scope === 'full' ? 'full ' : 'short ') + key)
        assert.equal(Number(line[0]), p.measured)
        assert.deepEqual(p[scope][key], readEstimate(line, true), scope + ' ' + key)
        const summary = row(report, 'Ranking', key === 'M' ? 'Raw momentum' : key)
        assert.equal(p[scope][key].mean, Number(summary[(scope === 'full' ? 0 : 2) + i].split(' / ')[0]))
      }
  })
  test(
    policy + ' · F5 decisions, next-grid RV and observed baskets have independent denominators',
    () => {
      for (const k of ['admit', 'veto']) {
        const g = p[k],
          state = k[0].toUpperCase() + k.slice(1)
        const [signals, , gross, , , observed, positive, , , next, rate] = row(gate, 'Condition', state)
        assert.deepEqual(
          [g.signals, g.grossF, g.observed, g.positive, g.next, g.rate],
          [signals, gross, observed, positive, next, rate].map(Number),
        )
        const summary = row(report, 'F1 policy and decision', min + ' ' + k)
        assert.equal(g.high + '/' + g.next + ' (' + g.rate.toFixed(1) + '%)', summary[2])
        assert.equal(g.positive + '/' + g.observed, summary[4])
        assert.equal(+summary[3], g.grossF)
      }
      assert.equal(p.admit.signals + p.veto.signals, p.history)
      assert.ok(p.veto.signals < study.minimumInference)
      assert.ok(
        gate.includes(
          'Missed rebounds after a veto ' +
            p.veto.positive +
            '/' +
            p.veto.observed +
            ' observed F baskets, mean of positive outcomes ' +
            p.missedMean.toFixed(2) +
            ' bp. Negative baskets ' +
            p.negative +
            ', mean of negative outcomes ' +
            p.avoidedMean.toFixed(2) +
            ' bp.',
        ),
      )
      for (const [name, values] of [
        ['Current X', p.withMarket],
        ['Market missing', p.withoutMarket],
      ]) {
        const [dates, mean] = row(gate, 'Series', name)
        assert.deepEqual(values, { count: +dates, mean: +mean })
      }
    },
  )
}
test('post-result split and frozen verdicts are taken from the dedicated tables', () => {
  const { shared, extra } = composition
  assert.deepEqual(row(detail, 'Measurable F/B dates', 'Both').map(Number), [
    shared.count,
    shared.strict,
    shared.sensitivity,
  ])
  assert.deepEqual(row(detail, 'Measurable F/B dates', '58 only'), [
    String(extra.count),
    'NA',
    extra.sensitivity.toFixed(2),
  ])
  assert.equal(shared.count + extra.count, findings['58/60'].measured)
  for (const [id, verdict] of Object.entries(verdicts)) {
    const [endpoint, strict, ci, other, status] = row(detail, 'Input | Endpoint', id)
    assert.deepEqual(verdict, {
      endpoint,
      strict: +strict,
      hac: ci === 'insufficient' ? null : JSON.parse(ci),
      sensitivity: +other,
      verdict: status[0].toUpperCase() + status.slice(1),
    })
  }
})
test('published population, period, evidence gaps and inference floor', () => {
  const [, , missing] = row(
    readiness,
    'Guarded check',
    'Live dates / regular dates / absent scheduled dates',
  )[0].split(' / ')
  assert.equal(study.missingSessions, Number(missing))
  assert.ok(report.includes('break ' + study.brokenPairs + ' adjacent pairs'))
  assert.ok(report.includes(study.labels + ' retained labels'))
  assert.equal(
    study.verifiedKeys,
    Number(
      row(
        readiness,
        'Guarded check',
        'Verified dated exchange keys / formal eligible securities',
      )[0].split(' / ')[0],
    ),
  )
  assert.ok(detail.includes('out of ' + study.scheduled + '. All outcome tables use ' + study.mature))
  assert.ok(detail.includes('at least ' + study.minimumInference + ' usable cohorts'))
  for (const date of [study.from, study.to, study.firstSignal]) {
    const label = new Date(date).toLocaleDateString('en-GB', {
      timeZone: 'UTC',
      year: 'numeric',
      month: 'long',
      day: 'numeric',
    })
    assert.ok(readiness.includes(label))
  }
})
test('no modelled portfolios or reserved results can fill the pending interface', () => {
  assert.deepEqual(portfolioResults, {
    schema: 'fortitude.dashboard.c3c.aggregate.v1',
    source: 'Modelled portfolio simulation',
    status: 'Pending',
    reviewRevision: null,
    rows: [],
  })
  assert.throws(() => portfolioResults.rows.push({ source: 'synthetic' }))
  assert.deepEqual(reserved, { source: 'Reserved evaluation', status: 'Sealed' })
})
