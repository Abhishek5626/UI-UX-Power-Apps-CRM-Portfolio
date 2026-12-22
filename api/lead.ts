/** Golden-ticket emails (mascot gift): POST { email } saves one line, newest first. Read it in Upstash: leads:log, and in the Google Sheet the LEAD_HOOK_URL script writes to. Write-only: nothing here reads the list back out. */
const url = process.env.KV_REST_API_URL ?? process.env.UPSTASH_REDIS_REST_URL
const token = process.env.KV_REST_API_TOKEN ?? process.env.UPSTASH_REDIS_REST_TOKEN

const EMAIL = /^[^\s@]{1,64}@[^\s@]{1,190}\.[^\s@]{2,24}$/

export async function POST(request: Request) {
  if (!url || !token) return Response.json({ error: 'no_store' }, { status: 503 })
  let email = ''
  try {
    const body = (await request.json()) as { email?: unknown }
    email = typeof body.email === 'string' ? body.email.trim().toLowerCase() : ''
  } catch {}
  if (email.length > 254 || !EMAIL.test(email)) return Response.json({ error: 'bad_email' }, { status: 400 })
  const h = (name: string) => request.headers.get(name) ?? ''
  const entry = JSON.stringify({ time: new Date().toISOString(), email, site: h('host').slice(0, 60), country: h('x-vercel-ip-country').slice(0, 2) })
  const res = await fetch(`${url}/pipeline`, {
    method: 'POST',
    headers: { Authorization: `Bearer ${token}` },
    body: JSON.stringify([['LPUSH', 'leads:log', entry], ['LTRIM', 'leads:log', 0, 4999]]),
  })
  if (!res.ok) return Response.json({ error: 'store' }, { status: 502 })
  // Google Sheet + thank-you email (Apps Script web app in the user's Google account); the Upstash line above is already safe, so a hook failure never fails the claim.
  const hook = process.env.LEAD_HOOK_URL
  if (hook) {
    try {
      await fetch(hook, { method: 'POST', headers: { 'Content-Type': 'text/plain' }, body: JSON.stringify({ ...JSON.parse(entry), secret: process.env.LEAD_HOOK_SECRET }), signal: AbortSignal.timeout(8000) })
    } catch {}
  }
  return Response.json({ ok: true })
}
