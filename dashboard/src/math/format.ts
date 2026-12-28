export const num = (n: number, digits = 2) =>
  n
    .toLocaleString('en-IN', {
      minimumFractionDigits: digits,
      maximumFractionDigits: digits,
    })
    .replace('-', '−')
export const signed = (n: number, digits = 2) => (n > 0 ? '+' : '') + num(n, digits)
export const pct = (n: number | null, digits = 2, sign = false) =>
  n == null ? 'Unavailable' : (sign ? signed : num)(100 * n, digits) + '%'
export const inr = (value: string | number | null, digits = 2, sign = false) => {
  if (value == null) return 'Unavailable'
  const n = Number(value)
  return (n < 0 ? '−' : n && sign ? '+' : '') + '₹' + num(Math.abs(n), digits)
}
export const tone = (value: number | string | null) =>
  Number(value) < 0 ? 'loss' : Number(value) > 0 ? 'gain' : ''
export const dateLabel = (date: string, year = false) =>
  new Date(date + 'T00:00:00Z').toLocaleDateString('en-GB', {
    timeZone: 'UTC',
    day: '2-digit',
    month: 'short',
    year: year ? 'numeric' : undefined,
  })
export const clock = (i: number) => new Date((555 + i * 5) * 60000).toISOString().slice(11, 16)
export const session = (i: number) => (i === 60 ? 'Signal' : `D−${60 - i}`)
