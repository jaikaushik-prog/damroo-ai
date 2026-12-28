import { readHistorical } from '../src/evidence/historicalValidation.ts'
import { parsePreview } from '../src/evidence/validation.ts'
import { publishedPortfolio } from './portfolio.mjs'
import { attribution } from '../src/engine/attribution.ts'
import { gateExample } from '../src/engine/gates.ts'
import { readFileSync, writeFileSync } from 'node:fs'
import { labels, parseReport, requireValid, ids } from '../src/engine/contract.ts'
import { decision, execution, research } from '../src/engine/views.ts'

const folder = new URL('../.generated/', import.meta.url)
const read = (key) => JSON.parse(readFileSync(new URL(key + '.json', folder), 'utf8'))
const save = (key, view) => writeFileSync(new URL(key + '.json', folder), JSON.stringify(view))

const gates = Object.fromEntries(
  ['supplied', 'veto', 'missing', 'short'].map((key) => [key, gateExample(read('gate-' + key), key)]),
)
save('gates', gates)
const meta = labels.parse(read('labels'))
const desk = {}
const lab = {}
for (const fee of [20, 40]) {
  lab[fee] = research(parseReport(read('lab-' + fee), fee))
  requireValid(lab[fee].arms.F.days.length === 31, 'Expected the separate 31-session research example')
  for (const id of ids) {
    const label = meta.cases.find((c) => c.id === id)
    const report = parseReport(read(id + '-' + fee), fee)
    const snapshot = decision(read(id), report)
    requireValid(label && snapshot.gate === (id !== '03'), 'Invalid dashboard case binding')
    const result = execution(report, snapshot)
    requireValid(!snapshot.order || result.ticket, 'Missing example fills')
    requireValid(
      !result.ticket ||
        (id === '01'
          ? result.ticket.sell.reason === 'SCHEDULED'
          : result.ticket.sell.reason === 'STOP_OPEN'),
      'Unexpected case binding',
    )
    desk[id] ??= {}
    desk[id][fee] = snapshot
    save('open-' + id + '-' + fee, {
      ...result,
      attribution: attribution(report, result),
      title: label.title,
      id,
      fee,
    })
  }
}
requireValid(JSON.stringify(desk['01']) === JSON.stringify(desk['02']), 'Future leak at signal')
save('desk', { desk, paths: meta.illustration.paths })
save('research', lab)

parsePreview(read('validation-preview'))

// Separate from both synthetic projections and gross R3B diagnostics.
const published = new URL('../../examples/c3c/aggregate.json', import.meta.url)
save('c3c', publishedPortfolio(readFileSync(published, 'utf8')))

// Read only the fixed, approved C5B aggregate. A missing or changed
// publication fails the build. Never fill this slot with the preview.
const validation = readFileSync(new URL('../../examples/c5b/dashboard.json', import.meta.url), 'utf8')
await readHistorical(validation)
writeFileSync(new URL('c5b.json', folder), validation)
