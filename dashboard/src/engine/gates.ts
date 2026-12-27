import { z } from 'zod'
import { requireValid } from './contract.ts'

// Restrict the dashboard to the four known standalone synthetic traces.
// Preserve the three-state decision and intentionally discard model inputs.
const expected = {
  supplied: ['ADMIT', 'HMM', null, null],
  veto: ['DISCRETIONARY_BLOCK', 'SIMPLE', 'HMM_UNAVAILABLE_SIMPLE_FALLBACK', null],
  missing: ['ABSTAIN', 'NONE', null, 'MISSING_CURRENT_MARKET'],
  short: ['ABSTAIN', 'NONE', null, 'INSUFFICIENT_HISTORY'],
} as const
const input = z.object({
  schema: z.literal('fortitude.r3a.output.v1'),
  source: z.literal('synthetic'),
  gates: z.object({
    market_available: z.boolean(),
    f5: z.object({
      decision: z.enum(['ADMIT', 'DISCRETIONARY_BLOCK', 'ABSTAIN']),
      source: z.enum(['HMM', 'SIMPLE', 'NONE']),
      fallback: z.literal('HMM_UNAVAILABLE_SIMPLE_FALLBACK').nullable(),
      missing_reason: z.enum(['MISSING_CURRENT_MARKET', 'INSUFFICIENT_HISTORY']).nullable(),
    }),
    ungated: z.object({ decision: z.enum(['ADMIT', 'ABSTAIN']) }),
  }),
})
export function gateExample(value: unknown, key: keyof typeof expected) {
  const {
    gates: { market_available, f5, ungated },
  } = input.parse(value)
  const { decision, source, fallback, missing_reason } = f5
  const [state, from, rule, missing] = expected[key]
  requireValid(
    decision === state &&
      source === from &&
      fallback === rule &&
      missing_reason === missing &&
      market_available === (key !== 'missing') &&
      ungated.decision === (market_available ? 'ADMIT' : 'ABSTAIN'),
    'Invalid synthetic gate trace',
  )
  return { ...f5, market_available, ungated: ungated.decision }
}
export type GateExamples = Record<keyof typeof expected, ReturnType<typeof gateExample>>
