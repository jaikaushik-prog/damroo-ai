import { readFile } from 'node:fs/promises'
import assert from 'node:assert/strict'

export async function verifyValidation({
  page,
  click,
  see,
  text,
  capture,
  resize,
  requests,
  noOverflow,
  fits,
  origin,
}) {
  const doc = JSON.parse(
    await readFile(new URL('../.generated/validation-preview.json', import.meta.url), 'utf8'),
  )
  const select = (name) => page.getByRole('combobox', { name, exact: true })
  const period = select('Research period')
  const tabs = ['Performance', 'Robustness', 'Drawdown & halt', 'Confidence', 'Coverage']
  const table = (name) => page.getByRole('table', { name, exact: true })
  const ledger = table('Five-strategy comparison'),
    heat = table('Monthly return heatmap')
  const matrix = table('Configuration robustness matrix'),
    costs = table('Cost sensitivity')
  const num = (x, n = 2) =>
    x.toLocaleString('en-IN', { minimumFractionDigits: n, maximumFractionDigits: n }).replace('-', '−')
  const signed = (x, n = 2) => (x > 0 ? '+' : '') + num(x, n)
  const rate = (x, sign = true) => (x === null ? 'N/A' : (sign ? signed : num)(100 * x) + '%')
  const same = (a, b) => ['minimum', 'execution', 'fee_bp', 'slippage_bp'].every((k) => a[k] === b[k])
  const strategies = ['W0', 'WG', 'B', 'M', 'MG']
  const book = (arm, s = doc.primary) => doc.books.find((b) => same(b, s) && arm === b.arm)
  const checkSource = async () => {
    await see('Synthetic preview · Invented data only')
    await see('Reserved evaluation')
    assert.equal(await period.inputValue(), 'Synthetic preview')
    assert.doesNotMatch(
      await text(),
      /₹|−8\.48%|−13\.40 bp|24\.29%|September 2018|Outcome hidden|Case 0/,
    )
    assert.equal(await page.locator('.timeplot,[data-path],.account,.print-sheet').count(), 0)
  }
  const top = async () => {
    await page.mouse.move(0, 0)
    await page.evaluate(() => window.scrollTo(0, 0))
  }
  await click('Open historical portfolio')
  await page.locator('.timeplot').waitFor()
  assert.equal(await period.inputValue(), 'Development')
  assert.deepEqual(await period.locator('option').allTextContents(), [
    'Development 2016–2021',
    'Validation 2022–2023',
    'Reserved evaluation — sealed',
  ])
  assert.ok(await period.locator('option').last().isDisabled())
  await period.selectOption('Validation')
  await page.waitForURL(origin + '/#validation')
  await see('Awaiting the reviewed aggregate')
  assert.doesNotMatch(await text(), /₹|−8\.48%|W0 net|Synthetic preview ·|Outcome hidden/)
  assert.equal(await page.locator('table,.timeplot,.validation').count(), 0)
  assert.ok(!requests.some((url) => url.includes('/validation-preview-')))
  await capture('validation-pending')
  await click('Open synthetic preview')
  await ledger.waitFor()
  await checkSource()
  await see('Original baseline')
  await see('Experimental challenger')
  assert.ok(requests.some((url) => url.includes('/validation-preview-')))
  const books = strategies.map((a) => book(a))
  for (const [i, b] of books.entries()) {
    const cells = await ledger.locator('tbody tr').nth(i).locator('td').allTextContents()
    assert.deepEqual(cells, [
      num(b.end_nav),
      rate(b.net_return),
      rate(b.max_drawdown, false),
      num(b.sharpe),
      rate(b.mean_exposure, false),
      num(b.fees, 3),
      num(b.slippage, 3),
    ])
  }
  for (const year of ['2001', '2002']) {
    await click(year)
    const start = year === '2001' ? 0 : 12
    assert.deepEqual(
      await heat.locator('td button').allTextContents(),
      books.flatMap((b) => b.monthly_return.slice(start, start + 12).map((r) => rate(r))),
    )
  }
  await click('2001')
  await heat.locator('.unobserved').first().focus()
  await page.keyboard.press('Enter')
  await see('May 2001 · Unavailable')
  await click('Inspect B risk')
  await see('2 · Provisional')
  await see('The export contains no daily NAV series')
  const risk = page.locator('button.dd-line')
  for (const [i, b] of books.entries()) {
    await risk.nth(i).click()
    assert.ok((await risk.nth(i).innerText()).includes(rate(b.max_drawdown, false)))
    assert.ok((await page.locator('.halt-story').innerText()).includes(b.halt ? 'Halted' : 'No halt'))
  }
  await click('Reset comparison')
  await click('Robustness')
  const cells = matrix.locator('td button')
  assert.equal(await cells.count(), 24)
  const settings = [60, 58].flatMap((minimum) =>
    ['09:20', '09:25'].flatMap((execution) =>
      [20, 40].flatMap((fee_bp) =>
        [0, 5, 10].map((slippage_bp) => ({ minimum, execution, fee_bp, slippage_bp })),
      ),
    ),
  )
  const compare = (s) => doc.comparisons.find((r) => same(s, r) && r.pair === 'WG-W0')
  const lifts = settings.map((s) => signed(compare(s).lift_pp) + ' pp')
  assert.deepEqual(
    (await cells.allTextContents()).map((v) => v.replace('★ ', '')),
    lifts,
  )
  for (const arm of strategies) {
    await click(arm)
    assert.deepEqual(
      (await cells.allTextContents()).map((v) => v.replace('★ ', '')),
      settings.map((s) => rate(book(arm, s).net_return)),
    )
  }
  await click('WG − W0')
  for (const [index, s] of settings.entries()) {
    await cells.nth(index).click()
    assert.equal(await cells.nth(index).getAttribute('aria-pressed'), 'true')
    const row = await costs.locator('tr.selected td').allTextContents()
    const wg = book('WG', s)
    assert.deepEqual(row.slice(0, 6), [
      rate(book('W0', s).net_return),
      rate(wg.net_return),
      lifts[index],
      num(wg.fees, 3),
      num(wg.slippage, 3),
      num(wg.turnover) + '×',
    ])
  }
  await click('Open selected books')
  assert.equal(await select('Time IST').inputValue(), '09:25')
  assert.equal(await select('Pairs').inputValue(), '58')
  assert.equal(await select('Fee / side').inputValue(), '40')
  assert.equal(await select('Slip / side').inputValue(), '10')
  await click('Drawdown & halt')
  assert.equal(await page.locator('.timeplot,.chart').count(), 0)
  const example = settings.find((s) => compare(s).halt.through_pp !== null)
  await click('Robustness')
  await cells.nth(settings.indexOf(example)).click()
  await click('Drawdown & halt')
  const pair = compare(example)
  for (const x of [pair.halt.through_pp, pair.halt.after_pp, pair.lift_pp]) await see(signed(x) + ' pp')
  await top()
  await capture('validation-halt', true)
  await click('Confidence')
  assert.equal(await page.locator('.validation .settings').count(), 0)
  await see('Reference only')
  for (const method of ['HAC 5', 'HAC 40', 'Block', 'HAC 20']) {
    await click(method)
    assert.equal(await page.locator('.ci-plot').count(), 10)
    for (const r of doc.comparisons.filter((r) => r.daily.hac)) {
      const d = r.daily
      const ci = (method === 'Block' ? d.bootstrap : d.hac[method.slice(4)]).ci95_bp
      await see(signed(ci[0], 3) + ' to ' + signed(ci[1], 3))
    }
  }
  await click('Coverage')
  assert.equal(await select('Pairs').inputValue(), String(example.minimum))
  await select('Time IST').selectOption('09:25')
  await see('Complete selections · 09:25')
  await click('58/60')
  await see('Missing market input')
  await see('Intentional veto')
  const adm = table('Coverage and admission').locator('tbody tr')
  assert.deepEqual(
    await adm.nth(4).locator('td').allTextContents(),
    [60, 58].map((m) => String(doc.coverage[m].gates.ADMIT)),
  )
  await click('Reset comparison')
  for (const [width, height] of [
    [1440, 900],
    [1366, 768],
    [1920, 1080],
    [1152, 864],
    [900, 900],
    [390, 844],
    [360, 760],
  ]) {
    await resize(width, height)
    for (const [i, name] of tabs.entries()) {
      await click(name)
      await top()
      await noOverflow('validation ' + width + ' ' + name)
      if (!i && [1366, 1440].includes(width)) await fits('.heat-panel')
      if (width === 1440) {
        await checkSource()
        const shot = [
          'validation-preview',
          'validation-matrix',
          null,
          'validation-confidence',
          'validation-coverage',
        ][i]
        if (shot) await capture(shot, true)
      }
      if (width === 390 && !i) await capture('validation-mobile', true)
    }
  }
  await click('Back to validation')
  await see('Awaiting the reviewed aggregate')
  await noOverflow('validation pending mobile')
  await period.selectOption('Development')
  await page.locator('.timeplot').waitFor()
  await see('−8.48%')
  assert.doesNotMatch(await text(), /Invented data only|C5B|confidence interval method/)
  await page.goto(origin + '/#validation-preview')
  await ledger.waitFor()
  await checkSource()
  await click('Previous step')
  await see('Awaiting the reviewed aggregate')
  assert.ok(!requests.some((url) => url.includes('/open-') || url.includes('/reserved')))
  await click('Reset demo')
  await resize(1366, 768)
  console.log(
    'D7 · 24 settings, five books, monthly returns, halt splits, four CI methods, coverage and seven viewport sizes checked',
  )
}
