import { readFileSync, writeFileSync } from 'node:fs'
import { labels, parseReport, requireValid, ids } from '../src/engine/contract.ts'
import { decision, execution, research } from '../src/engine/views.ts'

const folder = new URL('../.generated/', import.meta.url)
const read = (key) => JSON.parse(readFileSync(new URL(key + '.json', folder), 'utf8'))
const save = (key, view) => writeFileSync(new URL(key + '.json', folder), JSON.stringify(view))

const meta = labels.parse(read('labels'))
const desk = {}
const lab = {}
for (const fee of [20, 40]) {
  lab[fee] = research(parseReport(read('lab-' + fee), fee))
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
    save('open-' + id + '-' + fee, { ...result, title: label.title, id, fee })
  }
}
requireValid(JSON.stringify(desk['01']) === JSON.stringify(desk['02']), 'Future leak at signal')
save('desk', { desk, paths: meta.illustration.paths })
save('research', lab)
