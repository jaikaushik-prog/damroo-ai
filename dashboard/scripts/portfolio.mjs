import { createHash } from 'node:crypto'
import { parseAggregate } from '../src/evidence/portfolio.ts'

// Pin the reviewed public file independently of checkout line endings.
// A new export needs a fresh review, even if the schema stays the same.
export function publishedPortfolio(raw) {
  const value = JSON.parse(raw)
  parseAggregate(value)
  const digest = createHash('sha256').update(JSON.stringify(value)).digest('hex')
  if (digest !== '2f3b470140250b29467ee87d43f4f75f60c94959ec1a4219866d5203268c2256')
    throw new Error('C3C aggregate differs from the reviewed 51b166a publication')
  return value
}
