import { chromium } from 'playwright-core'
import { createServer } from 'node:http'
import { readFile } from 'node:fs/promises'
import { extname } from 'node:path'
import assert from 'node:assert/strict'

const types = {
  '.js': 'text/javascript',
  '.css': 'text/css',
  '.woff2': 'font/woff2',
  '.svg': 'image/svg+xml',
  '.html': 'text/html',
}
const server = createServer(async (request, reply) => {
  const path = request.url === '/' ? 'index.html' : request.url.slice(1)
  if (!/^(index\.html|fortitude\.svg|assets\/[\w.-]+)$/.test(path)) return reply.writeHead(404).end()
  try {
    const content = await readFile('dist/' + path)
    reply.writeHead(200, { 'Content-Type': types[extname(path)] }).end(content)
  } catch {
    reply.writeHead(404).end()
  }
})
await new Promise((resolve) => server.listen(0, '127.0.0.1', resolve))
const origin = 'http://127.0.0.1:' + server.address().port
let browser
try {
  const executablePath = process.env.BROWSER_PATH
  browser = await chromium.launch(executablePath ? { executablePath } : { channel: 'msedge' })
  const page = await browser.newPage({ reducedMotion: 'reduce' })
  page.setDefaultTimeout(4500)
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
  await resize(1366, 768)
  await page.goto(origin)
  await button('Stock A').waitFor()
  const fits = async (selector) => {
    await ready()
    const rect = await page.locator(selector).boundingBox()
    assert.ok(
      rect && rect.y >= 0 && rect.y + rect.height <= page.viewportSize().height,
      selector + ' clipped',
    )
  }
  const noOverflow = async (name) => {
    await ready()
    const overflow = await page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth)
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
  await closed()
  await fits('.ticket')
  await fits('.shortcuts')
  await fits('.account')
  await capture('laptop')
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
  await fits('.ticket')
  await closed()
  await capture('ticket')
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
  await click('Decision ticket')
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
  await click('Hide execution')
  await closed()
  await click('40 bp')
  await click('Stock B')
  await see('859 shares')
  await click('Reveal execution')
  await button('Next case').waitFor()
  await see('−₹2,594.18')
  await click('20 bp')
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
  await click('Compare')
  await see('+0.50%')
  await capture('compare', true)
  await click('Decision')
  await click('Next case')
  await closed()
  await click('Stock A')
  await see('STAY OUT')
  await click('Inspect veto')
  await button('Next case').waitFor()
  await see('SIMPLE_BLOCK')
  assert.equal(await page.locator('table caption').count(), 0)
  await capture('veto')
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
  await click('Research')
  await see('+₹1,366.40')
  await see('Partial · excluded')
  await capture('research', true)
  await click('Omissions')
  await click('O2 · Omit F2')
  await see('F − O2')
  await click('Coverage')
  await see('100 / 100')
  await click('Evidence')
  await see('Empirical evidence · Unavailable')
  await click('40 bp')
  await click('Portfolios')
  assert.doesNotMatch(await text(), /F · Net P&L\s*\+₹1,366/)
  await click('Risk')
  await see('−₹7,545.60')
  await changeSlider('First executable price', 95)
  await see('Within budget')
  await click('Reverse portfolio stress')
  await see('Halt triggered')
  await capture('risk', true)
  await changeSlider('Delayed sale price', 90)
  await see('3 of 10')
  await see('Below halt')
  await changeSlider('Delayed exits', 3)
  await see('Halt triggered')
  await page.getByRole('checkbox').check()
  await see('Unconfirmed')
  await click('40 bp')
  await see('859 shares')
  for (const [w, h] of [
    [1366, 768],
    [1152, 768],
    [900, 800],
    [768, 1024],
    [390, 844],
    [360, 740],
  ]) {
    await resize(w, h)
    await click('Reset demo')
    for (const name of ['Decision', 'Compare', 'Paths', 'Research', 'Risk']) {
      await click(name)
      if (name === 'Paths') await click('F3 · Shock')
      if (w === 390) await capture('mobile-' + name, true)
      if (w === 1366) await capture('laptop-' + name)
      await noOverflow(w + ' ' + name)
    }
    console.log(w + ' × ' + h + ' checked')
  }
  assert.deepEqual(errors, [])
  console.log('Screen walkthrough passed')
} finally {
  await browser?.close()
  server.close()
}
