import { readFile } from 'node:fs/promises'
import assert from 'node:assert/strict'

// Independent display checks use the approved input, never the view model.
export async function verifyHistorical({
  page,
  click,
  see,
  text,
  resize,
  requests,
  noOverflow,
  fits,
  origin,
  still,
}) {
  const published = JSON.parse(
    await readFile(new URL('../../examples/c5b/dashboard.json', import.meta.url), 'utf8'),
  )
  const field = (label) => page.getByRole('combobox', { name: label, exact: true })
  const period = field('Research period')
  const strategies = ['W0', 'WG', 'M', 'B', 'MG']
  const n = (value, digits = 2) =>
    value
      .toLocaleString('en-IN', { maximumFractionDigits: digits, minimumFractionDigits: digits })
      .replace('-', '−')
  const signed = (v, d) => (v > 0 ? '+' : '') + n(v, d)
  const pct = (value, sign = false) => (sign ? signed : n)(100 * value) + '%'
  const pp = (v) => signed(v) + ' pp'
  const date = (d) =>
    new Date(d + 'T00:00:00Z').toLocaleDateString('en-GB', {
      day: '2-digit',
      month: 'short',
      year: 'numeric',
      timeZone: 'UTC',
    })
  const same = (a, b) => ['minimum', 'execution', 'fee_bp', 'slippage_bp'].every((k) => a[k] === b[k])
  const settings = [60, 58].flatMap((minimum) =>
    ['09:20', '09:25'].flatMap((execution) =>
      [20, 40].flatMap((fee_bp) =>
        [0, 5, 10].map((slippage_bp) => ({ minimum, execution, fee_bp, slippage_bp })),
      ),
    ),
  )
  const book = (arm, s = published.primary) => published.books.find((b) => b.arm === arm && same(b, s))
  const compare = (pair, s) => published.comparisons.find((row) => row.pair === pair && same(s, row))
  const checkSource = async () => {
    await page.locator('.published').waitFor()
    assert.equal(await period.inputValue(), 'Validation')
    assert.ok(await period.locator('option').last().isDisabled())
    await see('Historical simulation')
    await see('WG beat W0 in all 24 settings')
    await see('WG earned a profit in 11 of 24')
    await see('lost money in 13')
    await see('momentum in 24 of 24')
    await see('120 of 120 halted')
    await see('120 had missing closes')
    assert.doesNotMatch(await text(), /₹|Invented data only|2001–2002|−13\.40 bp|Outcome hidden|Case 0/)
    assert.equal(await page.locator('.timeplot,[data-path],.print-sheet,.account,.waterfall').count(), 0)
  }
  await resize(1920, 1080)
  await click('Open historical portfolio')
  await page.locator('.timeplot').waitFor()
  await click('Weighting')
  await page.locator('.weight-study').waitFor()
  await still('14-weighting')
  assert.ok(!requests.some((url) => url.includes('/assets/c5b-')))
  await period.selectOption('Validation')
  await page.waitForURL(origin + '/#validation')
  await checkSource()
  assert.ok(requests.some((url) => url.includes('/assets/c5b-')))
  const heat = page.locator('.heat-panel')
  const ledger = page.locator('.strategy-ledger')
  const matrix = page.locator('.stress-grid td button')
  const render = async (s) => {
    const rows = strategies.map((a) => book(a, s))
    assert.deepEqual(
      await ledger.locator('tbody td').allTextContents(),
      rows.flatMap((b) => [
        n(b.end_nav),
        pct(b.net_return, true),
        pct(b.max_drawdown),
        n(b.sharpe),
        pct(b.mean_exposure),
        n(b.fees, 3),
        n(b.slippage, 3),
      ]),
    )
    assert.deepEqual(
      await page.locator('.relative-gap strong').allTextContents(),
      ['WG-W0', 'WG-M'].map((p) => pp(compare(p, s).lift_pp)),
    )
    for (const i of [0, 1]) {
      if (i) await click('2023')
      assert.deepEqual(
        await heat.locator('td button').allTextContents(),
        rows.flatMap((b) => b.monthly_return.slice(12 * i, 12 * i + 12).map((r) => pct(r, true))),
      )
    }
  }
  await heat.locator('tbody tr').nth(1).locator('button').nth(7).click()
  await see('Aug 2022 · +4.710%')
  await still('15-validation')
  await click('2023')
  await heat.locator('tbody tr').nth(1).locator('button').first().click()
  await still('16-months')
  await page.locator('.fee-strips button').last().click()
  assert.equal(await field('Fee / side').inputValue(), '40')
  assert.deepEqual(
    await page
      .locator('.win-cells')
      .evaluateAll((els) => els.map((el) => el.querySelectorAll('.gain').length)),
    [10, 1],
  )
  await click('Reset comparison')
  await click('Robustness')
  await still('17-costs')
  for (const metric of [...strategies, 'WG − M', 'WG − W0']) {
    await click(metric)
    assert.deepEqual(
      (await matrix.allTextContents()).map((t) => t.replace('★ ', '')),
      settings.map((s) =>
        metric.includes('−')
          ? pp(compare(metric.replace(' − ', '-'), s).lift_pp)
          : pct(book(metric, s).net_return, true),
      ),
    )
  }
  await still('18-lift')
  for (const [i, s] of settings.entries()) {
    await matrix.nth(i).click()
    const wg = book('WG', s)
    assert.deepEqual(await page.locator('.cost-comparison tr.selected td').allTextContents(), [
      pct(book('W0', s).net_return, true),
      pct(wg.net_return, true),
      pp(compare('WG-W0', s).lift_pp),
      n(wg.fees, 3),
      n(wg.slippage, 3),
      n(wg.turnover) + '×',
      date(wg.halt),
    ])
    await click('Open selected books')
    await render(s)
    if (i === settings.length - 1) await see('WG lost less than W0')
    await click('Robustness')
  }
  await click('Reset comparison')
  await click('Drawdown & halt')
  await still('19-halt')
  for (const [i, arm] of strategies.entries()) {
    const b = book(arm)
    await page.locator('button.dd-line').nth(i).click()
    await see('Halted ' + date(b.halt))
    assert.deepEqual(
      await page.locator('.risk-costs .metric strong').allTextContents(),
      [b.gross, -b.fees || 0, -b.slippage || 0, b.end_nav - 100].map((v) => signed(v, 3)),
    )
    const split = compare('WG-W0', published.primary)
    assert.deepEqual(
      await page.locator('.halt-split .metric strong').allTextContents(),
      [split.halt.through_pp, split.halt.after_pp, split.lift_pp].map(pp),
    )
  }
  await click('Confidence')
  await see('interval includes zero')
  await still('20-confidence')
  for (const method of ['HAC 20', 'HAC 5', 'HAC 40', 'Block']) {
    await click(method)
    const body = await page.locator('.confidence').innerText()
    for (const row of published.comparisons.filter((r) => r.daily.hac)) {
      const d = row.daily
      const bounds = (method === 'Block' ? d.bootstrap : d.hac[method.slice(4)]).ci95_bp
      assert.ok(body.includes(bounds.map((v) => signed(v, 3)).join(' to ')))
      assert.ok(body.includes(signed(d.mean_bp, 3)))
      assert.ok(body.includes(d.usable + ' / ' + d.possible))
    }
  }
  await click('Coverage')
  await still('21-coverage')
  for (const [i, m] of [60, 58].entries()) {
    await page.locator('.coverage-pair button').nth(i).click()
    const wg = book('WG', { ...published.primary, minimum: m })
    assert.deepEqual(
      await page.locator('.coverage-pair button').nth(i).locator('strong').allTextContents(),
      [pct(wg.net_return, true), pct(wg.max_drawdown), date(wg.halt)],
    )
    const c = published.coverage[m],
      g = c.gates
    const cells = page
      .locator('.support-grid table')
      .first()
      .locator('tbody td:nth-child(' + (i + 2) + ')')
    assert.deepEqual(
      await cells.allTextContents(),
      [
        c.in_bounds,
        g.MISSING_CURRENT_MARKET,
        g.INSUFFICIENT_HISTORY,
        g.DISCRETIONARY_BLOCK,
        g.ADMIT,
        c.matched['09:20'].complete,
        c.changed_sets,
        c.reordered_only,
        c.added + ' / ' + c.wg_slots,
      ].map(String),
    )
  }
  await click('Performance')
  await heat.locator('tbody tr').nth(1).locator('button').last().click()
  await still('22-sensitivity')
  await click('Reset comparison')
  await click('Confidence')
  await click('Why experimental?')
  await see('Chosen after development')
  await still('23-experimental')
  await page.locator('.validation-notes summary').click()
  for (const note of published.limitations) await see(note)
  await click('Why experimental?')
  for (const [w, h] of [
    [1920, 1080],
    [1440, 900],
    [1366, 768],
    [1152, 768],
    [900, 800],
    [768, 1024],
    [390, 844],
    [360, 740],
  ]) {
    await resize(w, h)
    for (const tab of ['Performance', 'Robustness', 'Drawdown & halt', 'Confidence', 'Coverage']) {
      await click(tab)
      await page.evaluate(() => window.scrollTo(0, 0))
      await noOverflow('C5B ' + tab + ' ' + w)
      if (w >= 1366 && tab === 'Performance') await fits('.heat-panel')
      if (w === 1920) await fits('.published>:nth-last-child(2)')
    }
  }
  await period.selectOption('Development')
  await page.locator('.timeplot').waitFor()
  assert.doesNotMatch(await text(), /WG beat W0 in all|Why experimental|11 of 24/)
  await page.goto(origin + '/#validation')
  await checkSource()
  assert.ok(
    !requests.some(
      (url) =>
        url.includes('/validation-preview-') || url.includes('/reserved') || url.includes('/open-'),
    ),
  )
  await click('Reset demo')
  await resize(1366, 768)
  console.log(
    'D8 · verified 120 displayed books, 2,880 months, paired statistics, 24 cost settings and eight viewport sizes',
  )
}
