import { ICONS } from './icons.ts'

export function Icon({ name, size = 16 }: { name: string; size?: number }) {
  return (
    <svg className="ck-i" width={size} height={size} viewBox="0 0 24 24" aria-hidden="true" dangerouslySetInnerHTML={{ __html: ICONS[name] }} />
  )
}
