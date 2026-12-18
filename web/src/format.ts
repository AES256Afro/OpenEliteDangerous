export const cr = (n: number | undefined | null) => (n == null ? '' : `${Math.round(n).toLocaleString('en-US')} Cr`)
export const num = (n: number | undefined | null, digits = 0) =>
  n == null ? '' : n.toLocaleString('en-US', { maximumFractionDigits: digits, minimumFractionDigits: digits })
export const ly = (n: number | undefined | null, digits = 1) => (n == null ? '' : `${num(n, digits)} ly`)
/** 19010800 -> "19.0M Cr": for species values and sums where the last digits do not matter. */
export const mcr = (n: number | undefined | null) => (n == null ? '' : n >= 1e9 ? `${(n / 1e9).toFixed(2)}B Cr` : n >= 1e6 ? `${(n / 1e6).toFixed(1)}M Cr` : n >= 1000 ? `${Math.round(n / 1000)}k Cr` : `${Math.round(n)} Cr`)
export const pct = (n: number | undefined | null) => (n == null ? '' : `${Math.round(n)}%`)

export function ago(iso: string | undefined | null): string {
  if (!iso) return ''
  const t = Date.parse(iso)
  if (Number.isNaN(t)) return ''
  const s = Math.max(0, Math.round((Date.now() - t) / 1000))
  if (s < 60) return `${s} s ago`
  const m = Math.round(s / 60)
  if (m < 60) return `${m} min ago`
  const h = Math.round(m / 60)
  if (h < 48) return `${h} h ago`
  return `${Math.round(h / 24)} d ago`
}

export function untilText(iso: string | undefined | null): string {
  if (!iso) return ''
  const t = Date.parse(iso)
  if (Number.isNaN(t)) return ''
  const s = Math.round((t - Date.now()) / 1000)
  if (s <= 0) return 'expired'
  const h = Math.floor(s / 3600)
  const m = Math.floor((s % 3600) / 60)
  if (h >= 48) return `${Math.floor(h / 24)} d left`
  if (h >= 1) return `${h} h ${m} min left`
  return `${m} min left`
}

export function hours(seconds: number | undefined | null): string {
  if (!seconds) return ''
  return `${Math.round(seconds / 3600).toLocaleString('en-US')} h`
}

/** "$int_hyperdrive_size5_class5_name;" -> "int hyperdrive size5 class5". For rows where no table knows the name. */
export function symbolToWords(sym: string): string {
  return sym
    .replace(/^\$/, '')
    .replace(/_name;$/i, '')
    .replace(/;$/, '')
    .replace(/_/g, ' ')
}

export function titleCase(s: string): string {
  return s.replace(/\b\w/g, (c) => c.toUpperCase())
}
