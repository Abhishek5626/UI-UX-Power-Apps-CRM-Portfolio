import type { ReactNode } from 'react'
import './lozenge.css'

/* A status label: a soft pill with a dot, in the Shipped badge's family. Appearance names follow Atlassian's Lozenge. */
export type LozengeAppearance = 'default' | 'success' | 'removed' | 'inprogress' | 'new' | 'moved'

/* The figures' tone names, mapped to the lozenge appearance that carries the same meaning. */
export const lozengeForTone: Record<string, LozengeAppearance> = {
  ok: 'success',
  go: 'success',
  high: 'success',
  ask: 'moved',
  look: 'moved',
  medium: 'moved',
  person: 'inprogress',
  rule: 'removed',
  stop: 'removed',
  low: 'removed',
  action: 'new',
  closed: 'default',
  none: 'default',
}

export function Lozenge({
  appearance = 'default',
  className,
  children,
}: {
  appearance?: LozengeAppearance
  /* Layout or animation hooks the surrounding figure still needs (position, timing); the look comes from here. */
  className?: string
  children: ReactNode
}) {
  return <span className={`lozenge is-${appearance}${className ? ` ${className}` : ''}`}>{children}</span>
}
