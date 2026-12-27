// Only the repository's two deterministic synthetic generators can feed the desk.
import { spawnSync } from 'node:child_process'
import { mkdirSync, writeFileSync, readFileSync } from 'node:fs'
import { fileURLToPath } from 'node:url'

const root = fileURLToPath(new URL('../../', import.meta.url))
const target = fileURLToPath(new URL('../.generated/', import.meta.url))
const windows = process.platform === 'win32'
const python = process.env.PYTHON || (windows ? 'py' : 'python3')
const flags = !process.env.PYTHON && windows ? ['-3.13', '-B'] : ['-B']

function run(args, input) {
  const result = spawnSync(python, [...flags, ...args], {
    input,
    cwd: root,
    encoding: 'utf8',
    maxBuffer: 32 * 1024 * 1024,
    windowsHide: true,
  })
  if (result.error || result.status !== 0) {
    throw result.error ?? new Error(result.stderr)
  }
  if (JSON.parse(result.stdout).source !== 'synthetic') throw Error('Expected synthetic data')
  return result.stdout
}

mkdirSync(target, { recursive: true })
const labels = readFileSync(root + 'examples/dashboard/cases.json', 'utf8')
writeFileSync(target + 'labels.json', labels)
for (const id of ['01', '02', '03', 'lab']) {
  const scenario = run(
    id === 'lab' ? ['examples/c2b/fixture.py'] : ['examples/dashboard/fixture.py', '--case', id],
  )
  if (id !== 'lab') writeFileSync(target + id + '.json', scenario)
  for (const fee of [20, 40]) {
    const report = run(['-m', 'fortitude.c2b', '-', '--arms', 'all', '--fee-bps', String(fee)], scenario)
    writeFileSync(target + `${id}-${fee}.json`, report)
    console.log(`Generated ${id} · ${fee} bp per side`)
  }
}
