import { dateLabel, num, pct } from '../math/format'
import type { Active, Arm, Tracked } from './settings'
import type { Book } from './portfolio'
export const names: Record<Arm, string> = {
  F: 'Fortitude',
  B: 'Residual momentum',
  M: 'Conventional momentum',
  U: 'Ungated Fortitude',
  MG: 'Gated momentum',
  R: 'Simple gate',
  O1: 'Omit F1 · Residual',
  O2: 'Omit F2 · Durability',
  O3: 'Omit F3 · Defence',
  O4: 'Omit F4 · Recovery',
  O5: 'Omit F5 · Gate',
  BH10: 'Passive context',
}
export const colors: Record<Tracked, string> = {
  F: 'var(--lime)',
  B: 'var(--a)',
  M: 'var(--b)',
  U: '#c0a3ff',
}
export const pp = (n: number) => (n > 0 ? '+' : '') + num(n) + ' pp'
export const net = (value: number | null, digits = 2) => pct(value, digits, true)
export const when = (day: string | null) => (day ? dateLabel(day, true) : 'No halt')
export const ratio = (v: number | null) => (v === null ? 'Unavailable' : num(v))
export const choiceLabel = (arm: Active) => arm + ' · ' + names[arm]
export const dateTitle = (b: Book) => (b.halt ? 'Halted ' + when(b.halt) : 'No halt')
