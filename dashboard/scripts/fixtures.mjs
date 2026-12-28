// Only allowlisted, deterministic synthetic inputs feed the desk.
import { spawnSync } from 'node:child_process'
import { mkdirSync, writeFileSync, readFileSync } from 'node:fs'
import { fileURLToPath } from 'node:url'

const root = fileURLToPath(new URL('../../', import.meta.url))
const target = fileURLToPath(new URL('../.generated/', import.meta.url))
const windows = process.platform === 'win32'
const python = process.env.PYTHON || (windows ? 'py' : 'python3')
const flags = !process.env.PYTHON && windows ? ['-3.13', '-B'] : ['-B']

function run(args, input, source = (doc) => doc.source) {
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
  if (source(JSON.parse(result.stdout)) !== 'synthetic') throw Error('Expected synthetic data')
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

// Independent R3A examples. Only use copies in memory. No probability is
// estimated, and no R3A field is passed to the C2B portfolio simulator.
const sample = JSON.parse(readFileSync(root + 'r3a/example.in.json', 'utf8'))
if (sample.source !== 'synthetic' || sample.schema !== 'fortitude.r3a.input.v1')
  throw Error('Expected synthetic gate input')
const unsupported = { ...sample, candidates: [], stress_by_seed: {} }
const gateExamples = {
  supplied: sample,
  missing: { ...unsupported, today: { ...sample.today, intervals: null } },
  short: unsupported,
  veto: {
    ...unsupported,
    prior_regular_rv: Array(126).fill(0),
    prior_members: Object.fromEntries(
      Object.entries(sample.prior_members).map(([name, closes]) => [name, closes.map(() => 100)]),
    ),
  },
}
for (const [key, input] of Object.entries(gateExamples)) {
  const trace = run(['-m', 'r3a'], JSON.stringify(input))
  writeFileSync(target + 'gate-' + key + '.json', trace)
}

// Standalone invented reporting fixture. No historical input route.
const preview = run(['-m', 'dashboard.scripts.validation_fixture'], undefined, (doc) => doc.evidence)
writeFileSync(target + 'validation-preview.json', preview)
