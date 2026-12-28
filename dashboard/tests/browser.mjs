import { verifyHistorical } from './historical-validation-browser.mjs'
import { verifyValidation } from './validation-browser.mjs'
import { verifySimulation, verifyTour } from './simulation-browser.mjs'
import { chromium } from 'playwright-core'
import assert from 'node:assert/strict'
import { serve } from '../dist/demo.mjs'
const { server, origin } = await serve(new URL('../dist/', import.meta.url))
let browser
try {
  const executablePath = process.env.BROWSER_PATH
  browser = await chromium.launch(executablePath ? { executablePath } : { channel: 'msedge' })
  const page = await browser.newPage({ reducedMotion: 'reduce' })
  page.setDefaultTimeout(24000)
  const errors = [],
    requests = []
  page.on('pageerror', (error) => errors.push(error.message))
  page.on('console', (msg) => {
    if (msg.type() === 'error') errors.push(msg.text())
  })
  await page.route('**/*', (route) => {
    const url = route.request().url()
    requests.push(url)
    if (url.startsWith(origin + '/')) return route.continue()
    errors.push('External request')
    return route.abort()
  })
  const resize = (width, height) => page.setViewportSize({ width, height })
  const button = (name) => page.getByRole('button', { name, exact: true })
  const click = (name) => button(name).click()
  const text = () => page.locator('body').innerText()
  const see = async (value) =>
    assert.ok(
      (await text()).replaceAll('-', '−').includes(value.replaceAll('-', '−')),
      'Missing ' + value,
    )
  const ready = async () => {
    await page.evaluate(() => document.fonts.ready)
    await page.evaluate(
      () => new Promise((resolve) => requestAnimationFrame(() => requestAnimationFrame(resolve))),
    )
  }
  const capture = async (name, fullPage = false) => {
    await ready()
    await page.screenshot({ path: '.browser/' + name + '.png', fullPage })
  }
  const still = async (name) => {
    assert.deepEqual(page.viewportSize(), { width: 1920, height: 1080 })
    await page.mouse.move(0, 0)
    await page.evaluate(() => {
      document.activeElement?.blur()
      window.scrollTo({ top: 0, behavior: 'instant' })
    })
    await ready()
    await noOverflow(name)
    const png = await page.screenshot({
      path: '.browser/' + name + '.png',
      animations: 'disabled',
      caret: 'hide',
      fullPage: false,
    })
    assert.equal(png.readUInt32BE(16), 1920)
    assert.equal(png.readUInt32BE(20), 1080)
  }
  const checkPrint = async (key, expected) => {
    await page.emulateMedia({ media: 'print' })
    await ready()
    const pageText = await text()
    assert.match(pageText, /Investment Decision Memo/)
    assert.doesNotMatch(pageText, /Guided|Synthetic Research Lab|Sandbox fees/)
    if (expected) {
      assert.ok(pageText.includes(expected))
      assert.match(pageText, /Matched portfolios/)
    } else {
      assert.match(pageText, /Signal only/)
      assert.doesNotMatch(
        pageText,
        /Realised execution|Matched portfolios|4,131|891\.00|7,545|Ungated strategy/,
      )
    }
    const pdf = await page.pdf({ format: 'A4', preferCSSPageSize: true })
    assert.equal(pdf.toString('latin1').match(/\/Type\s*\/Page\b/g)?.length, 1, key + ' page count')
    if (key === '01-revealed' || key === '01-sealed')
      await page.locator('.print-sheet').screenshot({ path: '.browser/' + key + '.png' })
    await page.emulateMedia({ media: 'screen' })
    await ready()
    await page.evaluate(() => window.scrollTo(0, 0))
  }
  await resize(1366, 768)
  await page.goto(origin + '/#group-weighting')
  await page.locator('.weight-study').waitFor()
  await see('+24.29%')
  await see('−9.17%')
  assert.ok(!requests.some((url) => url.includes('/open-')))
  await click('Previous step')
  await see('−13.40 bp')
  assert.doesNotMatch(await text(), /24\.29%|25\.32 bp|33\.47-point gap/)
  await page.goto(origin + '/#historical-evidence')
  await page.getByRole('heading', { name: 'Did the ranking improve selection?' }).waitFor()
  await see('−13.40 bp')
  assert.doesNotMatch(await text(), /₹|Outcome hidden|Revealed/)
  assert.ok(!requests.some((url) => url.includes('/open-')))
  await click('View portfolio')
  await page.locator('.timeplot').waitFor()
  await click('Return to desk')
  await button('Stock A').waitFor()
  await page.waitForURL(origin + '/')
  await page.reload()
  await button('Stock A').waitFor()
  const fits = async (selector) => {
    await ready()
    const rect = await page.locator(selector).boundingBox()
    assert.ok(
      rect && rect.y >= 0 && rect.y + rect.height <= page.viewportSize().height,
      selector +
        ' clipped at ' +
        Math.round(rect?.y + rect?.height) +
        ' on ' +
        page.viewportSize().width,
    )
  }
  const noOverflow = async (name) => {
    await ready()
    const overflow = await page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth)
    if (overflow > 1)
      console.log(
        await page.evaluate(() =>
          [...document.querySelectorAll('body *')]
            .filter((e) => e.getBoundingClientRect().right > window.innerWidth)
            .slice(0, 7)
            .map((e) => e.tagName + '.' + e.className),
        ),
      )
    assert.ok(overflow <= 1, name + ' overflows by ' + overflow + ' px')
  }
  const changeSlider = async (name, n) => {
    await page.getByRole('slider', { name, exact: true }).evaluate((el, value) => {
      Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, 'value').set.call(el, String(value))
      el.dispatchEvent(new Event('input', { bubbles: true }))
    }, n)
  }
  const closed = async () => {
    await see('Outcome hidden')
    assert.doesNotMatch(
      await text(),
      /4,131|7,545|891\.00|Gap loss|Profitable selection|Market veto|stop held|STOP_OPEN/,
    )
  }
  const fee = (n) =>
    page
      .locator('.context')
      .getByRole('button', { name: n + ' bp' })
      .click()
  const standaloneFee = (n) =>
    page
      .locator('.hero, .options')
      .getByRole('button', { name: n + ' bp' })
      .click()
  const nav = (name) => page.getByRole('navigation').getByRole('button', { name }).click()
  const diagnostics = async () => {
    await see('Historical gross selection diagnostics')
    await see('Exploratory historical portfolio simulation')
    await see('Reserved evaluation')
    await see('Sealed')
    assert.doesNotMatch(
      await text(),
      /₹|Outcome hidden|Revealed|Case 0|Stock [AB]|SYNTHETIC DEMONSTRATION/,
    )
    assert.equal(await page.locator('.context,.print-sheet,.waterfall,.clock,.account').count(), 0)
    assert.equal(await page.getByRole('group', { name: /fee per side/i }).count(), 0)
  }
  await verifySimulation({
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
  })
  await verifyHistorical({ page, click, see, text, resize, requests, noOverflow, fits, origin, still })
  await verifyValidation({ page, click, see, text, capture, resize, requests, noOverflow, fits, origin })
  await closed()
  await fits('.ticket')
  await fits('.shortcuts')
  await fits('.account')
  await capture('laptop')
  await click('Launch 90-second presentation')
  await closed()
  await click('Exit tour')
  await click('Stock Intelligence')
  await see('B +13.75')
  await click('Reset demo')
  await click('Guide')
  await page.keyboard.press('Escape')
  await page.locator('.funnel button').click()
  await see('Full strategy')
  await click('Close')
  const chart = page.getByRole('slider', { name: 'Price and relative performance' })
  await chart.press('Home')
  await chart.press('ArrowRight')
  assert.equal(await chart.getAttribute('aria-valuenow'), '1')
  await page.mouse.move(0, 0)
  await chart.press('End')
  await click('Stock A')
  await see('BUY · Stock B')
  for (const v of ['900 shares', '≤ ₹102.00', '₹5,000', '₹5.00 below fill', 'No print or above limit'])
    await see(v)
  await fits('.ticket')
  await closed()
  await capture('ticket')
  await click('Open investment memo')
  await see('Supports · F2')
  await see('Opposes · F4')
  await page.evaluate(() => {
    window.print = () => {
      window.printCalls = (window.printCalls ?? 0) + 1
    }
  })
  await click('Print memo')
  assert.equal(await page.evaluate(() => window.printCalls), 1)
  await checkPrint('01-sealed')
  await closed()
  await click('Close')
  await click('Challenge the ranking')
  await see('B +13.75')
  const switches = page.getByRole('switch')
  for (let i = 0; i < 4; i++) {
    await switches.nth(i).click()
    assert.equal(await switches.nth(i).getAttribute('aria-checked'), 'false')
    await switches.nth(i).click()
  }
  await click('Omit F2')
  await see('A +3.33')
  await click('F1 only')
  await see('A +5.00')
  assert.equal(await switches.nth(0).isDisabled(), true)
  await click('Equal weights')
  await click('Inspect paths')
  await click('F3 · Shock')
  await see('A led by 3.0 bp')
  await click('Assess risk')
  await see('median turnover')
  await see('−₹4,867.20')
  for (const scope of ['Case', 'Sandbox'])
    await page.getByRole('group', { name: scope + ' fee per side' }).waitFor()
  await see('ADMIT')
  await click('Simple veto')
  await see('DISCRETIONARY_BLOCK')
  await see('HMM_UNAVAILABLE_SIMPLE_FALLBACK')
  await click('No current data')
  await see('ABSTAIN')
  await see('MISSING_CURRENT_MARKET')
  await click('Short history')
  await see('INSUFFICIENT_HISTORY')
  await click('Review decision')
  await closed()
  await see('Committee vote')
  await see('Stock A')
  await click('Historical Evidence')
  await diagnostics()
  await see('−13.40 bp')
  await see('−57.07 to +30.27 bp')
  await click('Previous step')
  await closed()
  await see('Stock A')
  await click('Previous step')
  await see('How much can we lose beyond the stop?')
  await click('Guided mode')
  assert.equal(await button('Previous step').count(), 0)
  await nav('Decision Review')
  await closed()
  await nav('Portfolio Desk')
  await click('Guided mode')
  assert.ok(!requests.some((url) => url.includes('/open-')))
  await click('Reveal execution')
  await button('Next case').waitFor()
  await see('+₹4,131.00')
  await see('+₹891.00')
  await see('₹98,200.00')
  await fits('.ticket')
  await click('D5')
  await see('SELL · Stock B is scheduled')
  await click('D6')
  await see('₹10,00,891.00')
  await click('View attribution')
  await see('−₹3,240.00')
  await see('−₹3,600.00')
  await see('+₹4,491.00')
  await see('Stock A net · −₹360.00')
  await see('+0.50%')
  await fits('.waterfall')
  await capture('review-laptop')
  await checkPrint('01-revealed', '+₹4,491.00')
  await click('Hide execution')
  await closed()
  await fee(40)
  await closed()
  await nav('Portfolio Desk')
  await click('Try again')
  await click('Stock B')
  await see('859 shares')
  await click('Reveal execution')
  await button('Next case').waitFor()
  await see('−₹2,594.18')
  await fee(20)
  await page.getByText('+₹4,131.00', { exact: true }).first().waitFor()
  await click('Case 02')
  await click('Keep the slot in cash')
  await closed()
  await click('Reveal execution')
  await button('Next case').waitFor()
  await see('−₹7,545.60')
  await see('−₹10,785.60')
  await click('D3')
  await see('no longer held')
  await resize(1440, 900)
  await page.mouse.move(1, 1)
  await capture('loss', true)
  await nav('Decision Review')
  await see('₹95.00 / ₹92.00')
  await see('−₹7,185.60')
  await checkPrint('02-revealed', '−₹10,785.60')
  await capture('review-loss', true)
  await nav('Stock Intelligence')
  await see('+0.50%')
  await capture('compare', true)
  await nav('Portfolio Desk')
  await click('Next case')
  await closed()
  await click('Stock A')
  await see('STAY OUT')
  await checkPrint('03-sealed')
  await click('Reveal gate impact')
  await button('Next case').waitFor()
  await see('SIMPLE_BLOCK')
  assert.equal(await page.locator('main table caption').count(), 0)
  await capture('veto')
  await click('View attribution')
  await see('Foregone net gain · ₹891.00')
  await see('No ticket')
  await capture('review-veto', true)
  await checkPrint('03-revealed', '+₹891.00')
  await fee(40)
  await page.getByText(/Loss avoided/).waitFor()
  await see('Loss avoided · ₹2,594.18')
  await fee(20)
  await page.getByText(/Foregone net gain/).waitFor()
  await click('Check history')
  await diagnostics()
  await click('View portfolio')
  await page.locator('.timeplot').waitFor()
  await click('Return to desk')
  await click('Next case')
  await page.mouse.move(1, 1)
  await capture('decision', true)
  await page.locator('.tile').nth(0).click()
  await see('70 / 70')
  await click('Missing bar')
  await see('63 / 70')
  await click('Decision ticket')
  await page.locator('.tile').nth(1).click()
  await see('−14.0 bp')
  await see('+43.0 bp')
  await see('Stock B leads by 57.0 bp')
  await page.getByRole('button', { name: /After follow-up/ }).click()
  assert.equal(
    await page.getByRole('slider', { name: 'Five-minute stocks' }).getAttribute('aria-valuenow'),
    '36',
  )
  await changeSlider('Session through', 35)
  await see('Follow-up pending')
  await click('Next bar')
  await see('−14.0 bp')
  await click('Missing bar')
  await see('Unobservable')
  await click('Decision ticket')
  await page.locator('.tile').nth(2).click()
  await see('11:20 / 11:40 / 13:55')
  await click('Incomplete')
  await see('never recovered')
  await click('Missing bar')
  await see('Unobservable')
  await click('Rewind')
  await click('Play session')
  await page.waitForFunction(() => Number(document.querySelector('.timeline input')?.value) > 0)
  await click('Pause')
  await click('F3 · Shock')
  const graph = page.getByRole('slider', { name: 'Five-minute stocks' })
  await graph.press('ArrowLeft')
  assert.equal(
    await graph.getAttribute('aria-valuenow'),
    await page.getByRole('slider', { name: 'Five-minute market' }).getAttribute('aria-valuenow'),
  )
  await page.mouse.move(0, 0)
  await graph.evaluate((el) => el.blur())
  await capture('paths', true)
  await click('F2 · Burst')
  await capture('burst', true)
  await click('F4 · Recovery')
  await capture('recovery', true)
  await nav('Decision Review')
  await closed()
  await see('Record the committee vote')
  await click('Synthetic Research Lab')
  await see('+₹1,366.40')
  await see('Partial · excluded')
  await page.getByRole('group', { name: 'Lab fee per side' }).waitFor()
  await capture('research', true)
  await click('Omissions')
  await click('O2 · Omit F2')
  await see('F − O2')
  await click('Coverage')
  await see('100 / 100')
  await click('Evidence')
  await see('Verified historical execution · Unavailable')
  assert.doesNotMatch(await text(), /117 \/ 267|−13.40 bp|Historical gross selection diagnostics/)
  await standaloneFee(40)
  await click('Portfolios')
  assert.doesNotMatch(await text(), /F · Net P&L\s*\+₹1,366/)
  await click('Decision Attribution')
  await closed()
  assert.doesNotMatch(await text(), /1,366|4,131|7,545|10,785/)
  await nav('Risk Management')
  await changeSlider('First executable price', 92)
  await see('−₹7,545.60')
  await changeSlider('First executable price', 95)
  await see('Within budget')
  await click('Reverse portfolio stress')
  await see('Halt triggered')
  await capture('reverse', true)
  await changeSlider('Delayed sale price', 90)
  await see('3 of 10')
  await see('Below halt')
  await changeSlider('Delayed exits', 3)
  await see('Halt triggered')
  await page.getByRole('checkbox').check()
  await see('Unconfirmed')
  await standaloneFee(40)
  await see('859 shares')
  await click('Single position')
  await changeSlider('First executable price', 90)
  assert.equal(await page.locator('.context [aria-pressed=true]').innerText(), '20 bp')
  await click('Simple veto')
  await capture('risk', true)
  await click('Reset demo')
  await click('Stock B')
  await click('Check ranking')
  await click('Omit F2')
  await capture('reversal', true)
  await click('Inspect paths')
  await click('Assess risk')
  await see('900 shares')
  await click('Review decision')
  await closed()
  await capture('memo', true)
  await click('Reveal decision attribution')
  await button('Hide execution').waitFor()
  await see('+₹4,131.00')
  await see('+₹891.00')
  await see('−₹3,240.00')
  await see('+₹4,491.00')
  await capture('review', true)
  await click('Check history')
  await diagnostics()
  await see('Guided · 06/07')
  for (const value of [
    '110 / 117',
    '55 / 110',
    '−13.40 bp',
    '−57.07 to +30.27 bp',
    '+72.34',
    '+85.74',
    '+94.20',
    '−20.45',
    '+27.29',
    '145',
    '−12.94 bp',
    '+27.77 bp',
  ])
    await see(value)
  await capture('historical', true)
  await click('Block')
  await see('−60.46 to +32.97 bp')
  await click('58/60 Sensitivity')
  await see('−26.32 to +38.93 bp')
  await click('HAC')
  for (const value of ['+6.70 bp', '−27.31 to +40.70 bp', '255 / 262', '+62.39', '+55.69', '+61.12'])
    await see(value)
  await capture('sensitivity', true)
  await click('Factor IC')
  await see('Screen only · No shortlist IC')
  await see('−0.0196 to +0.0103')
  await click('Block')
  await see('−0.0195 to +0.0107')
  await click('60/60 Primary')
  await click('HAC')
  await see('+0.0172')
  await see('−0.0070 to +0.0337')
  assert.equal(await page.locator('.verdicts span').filter({ hasText: 'Inconclusive' }).count(), 5)
  await capture('factors', true)
  await page.locator('button.range-row').filter({ hasText: 'F1' }).first().click()
  await see('B − M · −8.39 bp')
  assert.equal(await page.locator('.range-row[aria-pressed=true]').count(), 2)
  await click('Market gate')
  for (const value of [
    '89 signals',
    '11 signals',
    '4 missed rebounds',
    '+389.80 bp',
    '−550.39 bp',
    '18.1%',
    '54.5%',
    '6 of 11',
    '15 of 83',
    '20-cohort minimum',
  ])
    await see(value)
  await capture('gate-history', true)
  await click('58/60 Sensitivity')
  await see('5 missed rebounds')
  await see('8 of 13')
  await see('19 of 101')
  await click('Coverage')
  const branch = (name) => page.getByRole('group', { name }).innerText()
  for (const n of [263, 139, 121, 262, 255]) await see(n + ' / 267')
  await see('114 dates meet both tests')
  await click('60/60 Primary')
  await see('93 dates meet both tests')
  await see('117 / 267')
  assert.match(await branch('Market input branch'), /115 \/ 267[\s\S]*100 \/ 267/)
  assert.doesNotMatch(await branch('Market input branch'), /110 \/ 267/)
  assert.match(await branch('Pre-gate branch'), /117 \/ 267[\s\S]*110 \/ 267/)
  assert.doesNotMatch(await branch('Pre-gate branch'), /100 \/ 267/)
  await capture('coverage', true)
  await click('Method')
  for (const value of ['446', '18 / 36', '0 verified dated exchange keys', '02 Feb 2015', '31 Dec 2021'])
    await see(value)
  await diagnostics()
  await capture('methodology', true)
  await click('Previous step')
  await see('+₹4,491.00')
  assert.doesNotMatch(await text(), /−13.40 bp|Historical gross selection diagnostics/)
  assert.equal(await page.locator('.context [aria-pressed=true]').innerText(), '20 bp')
  await fee(40)
  await page.getByText('+₹3,590.62', { exact: true }).first().waitFor()
  await see('−₹2,594.18')
  await see('859 × ₹100.00')
  await checkPrint('01-40', '−₹2,594.18')
  await click('Check history')
  await diagnostics()
  await see('−13.40 bp')
  await click('Previous step')
  await see('−₹2,594.18')
  await click('Check history')
  await click('58/60 Sensitivity')
  await click('Reset demo')
  await closed()
  await button('Stock B').waitFor()
  for (const [width, height] of [
    [1366, 768],
    [1440, 900],
    [1920, 1080],
    [390, 844],
  ]) {
    await resize(width, height)
    await verifyTour({ page, click, see, button, closed, capture, fits, noOverflow, origin, still })
    console.log('Tour passed · ' + width)
  }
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
    await click('Reset demo')
    for (const name of [
      'Portfolio Desk',
      'Stock Intelligence',
      'Intraday Evidence',
      'Risk Management',
      'Decision Review',
    ]) {
      await nav(name)
      if (name === 'Intraday Evidence') {
        if (w === 1920) {
          await click('F2 · Burst')
          await still('24-burst')
          await click('F4 · Recovery')
          await still('25-recovery')
        }
        await click('F3 · Shock')
      }
      if (name === 'Risk Management' && w === 1920) {
        await click('Reverse portfolio stress')
        await still('26-stress')
        await click('Single position')
      }
      if (name === 'Portfolio Desk') {
        await noOverflow('blind ' + w)
        await click(w === 1920 ? 'Stock B' : 'Stock A')
      }
      if (name === 'Decision Review') {
        await closed()
        await click('Reveal decision attribution')
        await button('Hide execution').waitFor()
        await noOverflow('waterfall ' + w)
        if (w === 1366 || w === 1440) await fits('.waterfall')
        if (w === 1920) await still('27-profit')
        await click('Synthetic Research Lab')
        if (w === 1920) await still('28-lab')
        await noOverflow('lab ' + w)
        await click('Historical Evidence')
        for (const tab of ['Strategy', 'Factor IC', 'Market gate', 'Coverage', 'Method']) {
          await click(tab)
          await diagnostics()
          await noOverflow(tab + ' ' + w)
          if (w === 1920 && tab === 'Factor IC') await still('29-factors')
          if (w === 1920 && tab === 'Market gate') await still('30-market-gate')
          if (tab === 'Strategy' && (w === 1366 || w === 1440)) {
            await fits('.comparisons')
            await fits('.composition')
            if (w === 1366) await capture('historical-laptop')
          }
          if (w === 390) await capture('mobile-' + tab, true)
        }
        await click('Exploratory historical portfolio simulation')
        for (const tab of [
          'Performance',
          'Why we lost',
          'Strategies',
          'Weighting',
          'Risk review',
          'Cost stress',
          'Verdict',
        ]) {
          await click(tab)
          await diagnostics()
          await noOverflow('C3C ' + tab + ' ' + w)
          if (w === 1920 && tab === 'Strategies') await still('31-strategies')
          if (w === 1920 && tab === 'Cost stress') await still('32-cost-stress')
          if (w === 1920 && tab === 'Risk review') await still('33-development-risk')
          if (tab === 'Weighting') {
            if (w >= 1366) await fits('.weight-study')
            if (w === 1366) await capture('weighting-laptop')
            if (w === 390) await capture('weighting-mobile', true)
            for (const phase of ['Extra investments', 'After liquidation', 'Halt close']) {
              await click(phase)
              await noOverflow(phase + ' ' + w)
              assert.equal(await button(phase).getAttribute('aria-pressed'), 'true')
              if (w >= 1366) await fits('.weight-gap')
            }
            await page.locator('.weight-method summary').click()
            await noOverflow('Weighting method ' + w)
          }
          if (tab === 'Why we lost' && w >= 1366) {
            await fits('.halt-comparison')
            if (w === 1366) await capture('loss-laptop')
          }
          if (tab === 'Performance' && (w === 1366 || w === 1440)) {
            await fits('.performance-grid')
            if (w === 1366) await capture('simulation-laptop')
          }
          if (tab === 'Performance') {
            for (const portfolio of ['Conventional momentum', 'Fortitude']) {
              await click('Focus ' + portfolio)
              await ready()
              const gap = await page.locator('.timeplot').evaluate((el) => {
                const label = el.querySelector('.plot-label').getBoundingClientRect()
                const halt = el.querySelector('.halt-tag').getBoundingClientRect()
                return halt.left - label.right
              })
              assert.ok(gap > 2, 'Chart annotations overlap at ' + w + ' px')
            }
          }
          if (w === 390) await capture('mobile-' + tab, true)
        }
        await click('Decision Attribution')
      }
      if (w === 390) await capture('mobile-' + name, true)
      if (w === 1366) await capture('laptop-' + name)
      await noOverflow(w + ' ' + name)
    }
    console.log(w + ' × ' + h + ' checked')
  }
  // Force a missing receipt on a fresh page without affecting the success path.
  const missing = await browser.newPage()
  await missing.route('**/*', (route) => {
    const url = route.request().url()
    requests.push(url)
    if (!url.startsWith(origin + '/')) errors.push('External request')
    return url.startsWith(origin + '/') && !url.includes('/open-') ? route.continue() : route.abort()
  })
  await missing.goto(origin)
  await missing.getByRole('button', { name: 'Stock B', exact: true }).click()
  await missing.getByRole('button', { name: 'Reveal execution' }).click()
  await missing.getByRole('alert').waitFor({ timeout: 4500 })
  assert.match(await missing.locator('body').innerText(), /Execution unavailable/)
  assert.doesNotMatch(await missing.locator('body').innerText(), /4,131|891\.00/)
  await missing.getByRole('button', { name: 'Decision Review' }).click()
  await missing.getByRole('button', { name: 'Historical Evidence' }).click()
  assert.match(await missing.locator('body').innerText(), /−13.40 bp/)
  assert.doesNotMatch(await missing.locator('body').innerText(), /Execution unavailable|₹/)
  await missing.close()
  // Exercise the unsupported-report state without changing the build or synthetic data.
  const invalid = await browser.newPage()
  await invalid.route('**/*', (route) => {
    const url = route.request().url()
    requests.push(url)
    if (!url.startsWith(origin + '/')) {
      errors.push('External request')
      return route.abort()
    }
    if (
      url.includes('/assets/c3c-') ||
      url.includes('/assets/validation-preview-') ||
      url.includes('/assets/c5b-')
    )
      return route.fulfill({
        contentType: 'text/javascript',
        body: 'export default \'{"schema":"unsupported"}\'',
      })
    return route.continue()
  })
  await invalid.goto(origin + '/#portfolio-simulation')
  await invalid.getByRole('alert').waitFor({ timeout: 14000 })
  assert.match(await invalid.locator('body').innerText(), /fortitude\.c3c\.aggregate\.v1/)
  assert.doesNotMatch(await invalid.locator('body').innerText(), /₹|91\.52|lost money|demonstrated edge/)
  await invalid.goto(origin + '/#group-weighting')
  await invalid.getByRole('alert').waitFor()
  assert.doesNotMatch(await invalid.locator('body').innerText(), /24\.29%|33\.47|25\.32 bp|gained at 60/)
  await invalid.getByRole('button', { name: 'Historical gross selection diagnostics' }).click()
  assert.match(await invalid.locator('body').innerText(), /−13.40 bp/)
  await invalid.goto(origin + '/#validation')
  await invalid.getByRole('alert').waitFor()
  assert.match(await invalid.locator('body').innerText(), /Historical validation unavailable/)
  assert.doesNotMatch(
    await invalid.locator('body').innerText(),
    /WG beat W0|Synthetic preview|11 of 24|2\.65%/,
  )
  assert.equal(await invalid.locator('table,.validation,.timeplot').count(), 0)
  await invalid.goto(origin + '/#validation-preview')
  await invalid.getByRole('alert').waitFor()
  assert.match(await invalid.locator('body').innerText(), /Synthetic preview unavailable/)
  assert.equal(await invalid.locator('table,.validation,.timeplot').count(), 0)
  await invalid.close()
  assert.deepEqual(errors, [])
  console.log('Screen walkthrough passed · ' + requests.length + ' loopback requests · 0 external')
} finally {
  await browser?.close()
  server.close()
}
