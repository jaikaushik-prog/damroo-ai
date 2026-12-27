import gateFile from '../../.generated/gates.json'
import type { GateExamples } from './gates.ts'
import type { Attribution } from './attribution.ts'
import blind from '../../.generated/desk.json'
import researchFile from '../../.generated/research.json'
import type { Fee, Id } from './contract.ts'
import type { Decision, Execution, Research } from './views.ts'

// Projected at dev/build time from the allowlisted fixtures by scripts/project.mjs.
export const gates = gateFile as GateExamples
export const desk = blind.desk as Record<Id, Record<Fee, Decision>>
export const paths = blind.paths
export const lab = researchFile as Record<Fee, Research>
export type Result = Execution & { attribution: Attribution; title: string; id: Id; fee: Fee }
const receipts = import.meta.glob<{ default: Result }>('../../.generated/open-{01,02,03}-{20,40}.json')
export async function reveal(id: Id, fee: Fee) {
  const { default: result } = await receipts[`../../.generated/open-${id}-${fee}.json`]()
  if (
    result.id !== id ||
    result.fee !== fee ||
    result.date !== desk[id][fee].date ||
    result.source !== 'synthetic'
  )
    throw Error('Invalid receipt')
  return result
}
