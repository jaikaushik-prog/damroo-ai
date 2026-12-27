export const armKeys = ['M', 'MG', 'B', 'F', 'R', 'U', 'O1', 'O2', 'O3', 'O4', 'O5'] as const
export type Arm = (typeof armKeys)[number]
export const factors = ['f1', 'f2', 'f3', 'f4'] as const
export type Factor = (typeof factors)[number]
export type Fee = 20 | 40
export const ids = ['01', '02', '03'] as const
export type Id = (typeof ids)[number]
