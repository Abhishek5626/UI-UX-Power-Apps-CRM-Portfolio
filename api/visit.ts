/** Visitor counter, shared by all the sites. POST counts a new visitor (once per browser, decided client-side) by country; GET reads. */
const url = process.env.KV_REST_API_URL ?? process.env.UPSTASH_REDIS_REST_URL
const token = process.env.KV_REST_API_TOKEN ?? process.env.UPSTASH_REDIS_REST_TOKEN

const redis = async (commands: (string | number)[][]) => {
  const res = await fetch(`${url}/pipeline`, { method: 'POST', headers: { Authorization: `Bearer ${token}` }, body: JSON.stringify(commands) })
  if (!res.ok) throw new Error(`redis ${res.status}`)
  return (await res.json()) as { result: unknown }[]
}

const read = async (number?: number) => {
  const [[, countries]] = [await redis([['HGETALL', 'visitors:countries']])].map((r) => [r, r[0].result as string[]])
  const byCountry: Record<string, number> = {}
  for (let i = 0; i < countries.length; i += 2) byCountry[countries[i]] = Number(countries[i + 1])
  const total = Object.values(byCountry).reduce((a, b) => a + b, 0)
  return Response.json({ total, number: number ?? null, countries: byCountry }, { headers: { 'cache-control': 'no-store' } })
}

export async function GET() {
  if (!url || !token) return Response.json({ error: 'no_store' }, { status: 503 })
  return read()
}

export async function POST(request: Request) {
  if (!url || !token) return Response.json({ error: 'no_store' }, { status: 503 })
  // From Vercel's own location headers and the user agent; no IP or identity is stored.
  const h = (name: string) => request.headers.get(name) ?? ''
  const country = /^[A-Z]{2}$/.test(h('x-vercel-ip-country')) ? h('x-vercel-ip-country') : 'XX'
  // Vercel opens every new deployment at its own preview address (from San Jose) to screenshot it; count only the real sites.
  const sites = ['ui-ux-power-apps-crm-portfolio.vercel.app', 'abhishek-portfolio-ui-ux.vercel.app', 'abhishek-portfolio-power-apps.vercel.app', 'abhishek-portfolio-relex.vercel.app', 'abhishek-portfolio-relex-power-apps.vercel.app']
  if (!sites.includes(h('host'))) return read()
  const ua = h('user-agent')
  const device = /iPad|Tablet/i.test(ua) ? 'tablet' : /Mobi|Android|iPhone/i.test(ua) ? 'mobile' : 'desktop'
  const entry = JSON.stringify({
    time: new Date().toISOString(),
    site: h('host').slice(0, 60),
    country,
    region: h('x-vercel-ip-country-region').slice(0, 10),
    city: (() => { try { return decodeURIComponent(h('x-vercel-ip-city')) } catch { return h('x-vercel-ip-city') } })().slice(0, 60),
    device,
  })
  const [visitor] = await redis([
    ['INCR', 'visitors:total'],
    ['HINCRBY', 'visitors:countries', country, 1],
    // One line per new visitor, newest first, capped so the store stays small. Read it in Upstash: visitors:log.
    ['LPUSH', 'visitors:log', entry],
    ['LTRIM', 'visitors:log', 0, 1999],
  ])
  return read(Number(visitor.result))
}
