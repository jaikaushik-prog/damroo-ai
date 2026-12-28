import assert from 'node:assert/strict'
import { readFile } from 'node:fs/promises'

// Exercise the built app against the published file, independently of the TS adapter.
export async function verifySimulation({
  page,
  click,
  see,
  text,
  capture,
  resize,
  diagnostics,
  closed,
  button,
  requests,
}) {
  const source = JSON.parse(await readFile('../examples/c3c/aggregate.json', 'utf8'))
  const books = source.books.map((r, index) => ({
    ...Object.fromEntries(source.columns.map((k, j) => [k, r[j]])),
    index,
  }))
  const slider = page.getByRole('slider', { name: 'Historical NAV and confirmed drawdown' })
  const setting = (label, value) =>
    page.getByRole('combobox', { name: label, exact: true }).selectOption(String(value))
  const at = async () => Number(await slider.getAttribute('aria-valuenow'))
  await click('Open historical portfolio')
  await slider.waitFor()
  assert.equal(new URL(page.url()).hash, '#portfolio-simulation')
  await diagnostics()
  await see('As-stored prices and assumed fills.')
  assert.doesNotMatch(await text(), /−13.40 bp|Gross five-session|₹|Case 0/)
  assert.ok(!requests.some((u) => u.includes('/open-')))
  await resize(1440, 900)
  assert.match(await text(), /Halted 24 Sept? 2018/)
  for (const v of ['91.52', '−8.48%', '−8.67%', '4.77%', '3.8442', '2 / 65']) await see(v)
  assert.equal(await page.locator('[data-halt]').count(), 4)
  assert.equal(await page.locator('[data-gap]').count(), 4)
  for (const path of await page.locator('[data-path=F] path').all()) {
    assert.equal((await path.getAttribute('d')).split('M').length, 6)
  }
  await page.mouse.move(0, 0)
  await capture('simulation', true)
  await click('Halt detail')
  await slider.press('ArrowRight')
  assert.equal(source.calendar[await at()], '2018-09-25')
  await see('91.52')
  await slider.evaluate((el) => el.blur())
  await capture('halt', true)
  await click('Next gap · 4')
  await see('Unconfirmed')
  assert.equal(source.calendar[await at()], '2017-06-27')
  await slider.press('Home')
  assert.equal(await at(), 0)
  await slider.press('End')
  assert.equal(await at(), source.calendar.length - 1)
  await slider.hover()
  assert.ok((await at()) > 0 && (await at()) < source.calendar.length - 1)
  for (const [a, name] of [
    ['M', 'Conventional momentum'],
    ['B', 'Residual momentum'],
    ['U', 'Ungated Fortitude'],
    ['F', 'Fortitude'],
  ]) {
    await click('Focus ' + name)
    const row = books.find((b) => b.arm === a && b.minimum === 60 && b.index in source.primary_nav)
    assert.equal(source.calendar[await at()], row.halt)
    assert.ok((await page.locator('.performance-strip').innerText()).includes(row.end_nav.toFixed(2)))
    const monthCells = (await page.locator('.months td').allInnerTexts()).map((n) => n.replace('−', '-'))
    const display = (n) => (n === null ? 'N/A' : (n > 0 ? '+' : '') + (n * 100).toFixed(3) + '%')
    assert.deepEqual(
      monthCells.filter((x) => x !== '—'),
      source.monthly[row.index].map(display),
    )
  }
  await click('Inspect F risk and exits')
  assert.match(await text(), /Halt · 24 Sept? 2018/)
  for (const v of [
    '27 of 50',
    '3.2375 NAV',
    '18 / 172',
    '65',
    '4 unconfirmed closes',
    '2,760',
    '1,329',
    '27 Jun 2017',
  ])
    await see(v)
  await capture('risk-review', true)
  await page.locator('.trade-details summary').click()
  await see('19.22 × initial NAV')
  await page.locator('.cohort-check summary').click()
  assert.equal(await page.locator('.cohort-check tbody tr').count(), 11)
  for (const row of source.endpoints.filter((r) => r[0] === 60)) {
    const cells = await page
      .locator('.cohort-check tbody tr')
      .filter({ hasText: new RegExp('^' + row[1] + ' ·') })
      .locator('td')
      .allInnerTexts()
    assert.deepEqual(
      cells.map((n) => n.replace('−', '-')),
      [...row.slice(2, 6).map(String), (row[6] > 0 ? '+' : '') + (row[6] * 100).toFixed(3) + '%'],
    )
  }
  await see('82 of 89 complete')
  await see('106 of 115 complete')
  await page.evaluate(() => window.scrollTo(0, 0))
  await click('Why we lost')
  await diagnostics()
  assert.equal(new URL(page.url()).hash, '#why-we-lost')
  for (const item of [
    '−4.6382',
    '−3.8442',
    '−8.4824',
    '48.22%',
    '65 of 89',
    '91.53',
    '91.52',
    '+7.78%',
    '−9.80%',
    '+23.49%',
    '+20.62%',
    '+4.65%',
  ])
    await see(item)
  assert.equal(await slider.count(), 0)
  assert.equal(await page.locator('.cohort-strip .ordered').count(), 24)
  await capture('why-we-lost', true)
  const chosen = page.locator('[data-halt-arm=M]')
  await chosen.hover()
  await chosen.focus()
  await page.keyboard.press('Enter')
  await see('M halted on 09 Nov 2016')
  await click('58/60')
  for (const item of ['+2.48%', '−13.12%', '+17.87%', '+7.64%', '−3.91%', '−20.90%']) await see(item)
  await capture('no-halt', true)
  await click('Strategies')
  await see('0.92 points ahead')
  await see('−8.07%')
  await see('+34.34%')
  await capture('strategies', true)
  for (const b of books.filter(
    (b) =>
      b.sizing === 'ATR' &&
      b.slippage_bp === 0 &&
      b.fee_bp === 20 &&
      b.execution === '09:20' &&
      b.minimum === 60,
  )) {
    const tr = page.locator('[data-arm=' + b.arm + ']')
    const cells = await tr.locator('td').allInnerTexts()
    assert.equal(cells[0], b.end_nav.toFixed(2))
    assert.equal(
      cells[1].replace('−', '-'),
      (b.net_return > 0 ? '+' : '') + (b.net_return * 100).toFixed(2) + '%',
    )
    assert.equal(cells[7], (b.mean_exposure * 100).toFixed(2) + '%')
  }
  await click('Inspect O3 · Omit F3 · Defence')
  await see('No halt')
  await see('+31.19%')
  await setting('Pairs', 58)
  assert.match(await text(), /Halt · 22 Sept? 2017/)
  await see('−7.79%')
  await click('Verdict')
  await see('48 / 48')
  assert.ok(await button('Compare equal and group weights').isEnabled())
  assert.ok(await button('Bounded recovery').isDisabled())
  await see('23 / 24 ATR')
  await see('+31.19%')
  await see('−7.79%')
  await capture('verdict', true)

  // These fixed aggregates have their own scope even after a sensitivity run.
  await click('Compare equal and group weights')
  await diagnostics()
  assert.equal(new URL(page.url()).hash, '#group-weighting')
  assert.equal(await button('Weighting').getAttribute('aria-pressed'), 'true')
  assert.equal(
    await page.locator('.simulation select, .simulation [role=slider], [data-path]').count(),
    0,
  )
  assert.doesNotMatch(await text(), /31\.19%|−13\.40 bp|−7\.79%|Bounded recovery|in every setting/)
  for (const value of [
    'Exploratory development results',
    '20 bp / side',
    'Equal weighting',
    'Group-balanced weighting',
    '+32.78 pp',
    '−0.48 pp',
    '82 complete dates',
    '+25.61 bp',
    '+25.32 bp',
    '−0.32 to +51.54 bp',
    '−1.43 to +52.06 bp',
    '33.47-point gap',
    'Assumed fills',
    '≈90%',
    '+3.35 pp through halt',
    '+30.11 pp after halt',
    '−3.46 NAV',
    '74 vs 0',
    '92 halt line',
    '94.38',
  ])
    await see(value)
  assert.deepEqual(await page.locator('.vote-split span').allInnerTexts(), [
    'F1 1/4',
    'F2 1/4',
    'F3 1/4',
    'F4 1/4',
    'F1 1/3',
    'F2 1/3',
    'F3 1/6',
    'F4 1/6',
  ])
  const outcomes = page.getByRole('table', {
    name: 'Portfolio simulation by coverage and ranking weights',
  })
  const visible = await outcomes.locator('tbody tr').evaluateAll((rows) =>
    rows.map((row) =>
      Array.from(row.querySelectorAll('td'))
        .slice(0, 3)
        .map((c) => c.innerText.trim()),
    ),
  )
  assert.deepEqual(visible, [
    ['−8.48%', '−8.67%', '−0.35'],
    ['+24.29%', '−5.62%', '0.75'],
    ['−8.69%', '−8.88%', '−0.47'],
    ['−9.17%', '−9.17%', '−0.55'],
  ])
  await page.mouse.move(0, 0)
  await capture('weighting', true)
  await button('Extra investments').press('Enter')
  await see('11 shared admissions')
  await see('0.1042 NAV')
  await click('After liquidation')
  await see('0.5574 points')
  await see('29.5565 more')
  await page.locator('.weight-method summary').press('Space')
  await see('−0.467 to +3.442 bp')
  await see('−0.427 to +0.119 bp')
  await click('Halt close')
  await see('92 halt line')
  await click('Cost stress')
  assert.equal(await page.getByRole('combobox', { name: 'Pairs' }).inputValue(), '58')
  assert.equal(new URL(page.url()).hash, '#portfolio-simulation')
  assert.doesNotMatch(await text(), /24\.29%|25\.32 bp|33\.47-point gap/)
  await click('Reset to primary setting')
  await see('−9.06%')
  await see('−9.94%')
  await capture('cost-stress', true)
  await click('40 / 10 bp')
  await see('Daily path unavailable')
  assert.equal(await slider.count(), 0)
  const bars = page.getByRole('slider', { name: 'Published monthly returns' })
  await bars.press('End')
  assert.equal(await bars.getAttribute('aria-valuenow'), '64')
  await bars.press('Home')
  await bars.press('ArrowRight')
  assert.match(await bars.getAttribute('aria-valuetext'), /Sep 2016/)
  await bars.evaluate((el) => el.blur())
  await capture('summary-only', true)
  await click('Show published 60/60 paths')
  await slider.waitFor()
  // Visit all 48 settings through real controls. Check exact selected values and path availability.
  for (const minimum of [60, 58]) {
    await setting('Pairs', minimum)
    for (const execution of ['09:20', '09:25']) {
      await setting('Time IST', execution)
      for (const sizing of ['ATR', 'EW']) {
        await setting('Sizing', sizing)
        for (const fee_bp of [20, 40]) {
          await setting('Fee / side', fee_bp)
          for (const slippage_bp of [0, 5, 10]) {
            await setting('Slip / side', slippage_bp)
            const b = books.find(
              (b) =>
                b.arm === 'F' &&
                b.minimum === minimum &&
                b.sizing === sizing &&
                b.slippage_bp === slippage_bp &&
                b.fee_bp === fee_bp &&
                b.execution === execution,
            )
            const fields = await page.locator('.performance-strip strong').allInnerTexts()
            assert.deepEqual(
              fields.map((v) => v.replace('−', '-')),
              [
                b.end_nav.toFixed(2),
                (b.net_return * 100).toFixed(2) + '%',
                (b.max_drawdown * 100).toFixed(2) + '%',
                (b.mean_exposure * 100).toFixed(2) + '%',
                b.fees.toFixed(4),
                b.slippage.toFixed(4),
                b.target_months + ' / ' + b.measured_months,
              ],
            )
            assert.equal(await slider.count(), Number(b.index in source.primary_nav))
          }
        }
      }
    }
  }
  await click('Strategies')
  await page.locator('.passive summary').click()
  await see('Largest terminal weight')
  await click('Previous step')
  await see('−13.40 bp')
  await click('Previous step')
  await closed()
  assert.ok(!requests.some((u) => u.includes('/open-')))
  await click('Reset demo')
  await resize(1366, 768)
  await button('Stock B').waitFor()
}

export async function verifyTour({
  page,
  click,
  see,
  button,
  closed,
  capture,
  fits,
  noOverflow,
  origin,
  still,
}) {
  const width = page.viewportSize().width
  async function shot(name, selector) {
    await noOverflow('Tour ' + name + ' ' + width)
    if (selector && width >= 1366) await fits(selector)
    if (width === 1440) {
      await page.mouse.move(0, 0)
      await capture('tour-' + name)
    }
    if (width === 1920) {
      const frames = {
        desk: '01-desk',
        ticket: '02-ticket',
        stocks: '04-reversal',
        shock: '06-follow-up',
        risk: '07-risk',
        review: '08-loss',
        veto: '09-veto',
        gross: '10-selection',
        simulation: '11-development',
        diagnosis: '12-loss-attribution',
        verdict: '13-verdict',
      }
      await still(frames[name])
      if (name === 'desk') await capture('desktop')
    }
    if (width === 390 && name === 'desk') await capture('mobile-tour')
  }
  async function blindVote() {
    await closed()
    for (const title of [
      'Stock Intelligence',
      'Intraday Evidence',
      'Risk Management',
      'Decision Review',
    ]) {
      assert.ok(await button(title).isDisabled())
    }
    assert.equal(await page.locator('.shortcuts,.funnel button,.print-sheet,.memo,.ranks').count(), 0)
    assert.equal(await button('Open historical portfolio').count(), 0)
    assert.doesNotMatch(
      await page.locator('body').innerText(),
      /BUY ·|STAY OUT|F5_BLOCK|SIMPLE_BLOCK|Blocked|Stock [AB] leads|13\.75|A \+3\.33|45\.25|46\.25|60\.00/,
    )
  }
  if (width === 1366) {
    await click('Guide')
    await capture('tour')
    await click('Start 90-second tour')
  } else if (width === 1440) {
    await page.goto(origin + '/#tour')
    await page.reload()
    await page.getByRole('status').first().waitFor()
  } else await click('Launch 90-second presentation')
  await see('90s · 01/10')
  await blindVote()
  await shot('desk', '.ticket')
  await button('Stock B').press('Enter')
  await see('BUY · Stock B')
  await shot('ticket', '.ticket')
  if (width === 1366) {
    await click('Try again')
    await blindVote()
    await click('Stock B')
  }
  await click('Check ranking')
  await see('B +13.75')
  if (width === 1920) await still('03-stocks')
  await button('Test without F2').press('Enter')
  await see('A +3.33')
  await shot('stocks', '.factorlist')
  await click('Inspect paths')
  await see('Stock A leads by 3.0 bp')
  await see('Follow-up pending')
  if (width === 1920) await still('05-shock')
  await click('Advance 30 min')
  await see('Stock B leads by 57.0 bp')
  await shot('shock', '.checkpoints')
  await click('Assess risk')
  await shot('risk', '.stress')
  await click('Review decision')
  await closed()
  await click('Reveal result')
  await button('Next vote').waitFor()
  await see('−₹10,785.60')
  await shot('review', '.waterfall')
  await click('Next vote')
  await blindVote()
  if (width === 1366) {
    await click('Previous step')
    await see('−₹10,785.60')
    await click('Next vote')
    await blindVote()
  }
  await click('Stock B')
  await see('STAY OUT')
  await click('Reveal result')
  await button('Next case').waitFor()
  await see('SIMPLE_BLOCK')
  await see('Foregone gain')
  await shot('veto', '.ticket')
  await click('Check history')
  await see('−13.40 bp')
  await shot('gross', '.comparisons')
  await click('View portfolio')
  await page.locator('.timeplot').waitFor()
  await see('90s · 08/10')
  await see('−8.48%')
  await shot('simulation', '.performance-grid')
  await click('Explain loss')
  await see('90s · 09/10')
  await see('−8.4824')
  await shot('diagnosis', '.halt-comparison')
  await click('See verdict')
  await see('90s · 10/10')
  await see('+31.19%')
  await shot('verdict', '.audit-reading')
  await click('Return to desk')
  await see('SIMPLE_BLOCK')
  await click('Reset demo')
  await closed()
}
