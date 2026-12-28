import { primary } from './settings.ts'

export const arms = ['W0', 'WG', 'B', 'M', 'MG'] as const
export type Strategy = (typeof arms)[number]
export const pairs = ['WG-W0', 'WG-B', 'WG-M', 'W0-B', 'W0-M'] as const
export const labels = {
  W0: 'Equal weights',
  WG: 'Group-balanced',
  B: 'Residual momentum',
  M: 'Conventional',
  MG: 'Gated momentum',
}
export const inks = { W0: 'var(--lime)', WG: 'var(--aqua)', B: 'var(--a)', M: 'var(--b)', MG: '#c0a3ff' }
export const reference = { ...primary, sizing: 'ATR' } as const
