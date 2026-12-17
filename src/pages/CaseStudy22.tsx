/*
 * Variant map: round-10 kept variants (taste/rounds/round-10), as components in src/components/variants/.
 * Picked to differ from ACR (CS18), Clinic Copilot (CS19), Keel (CS20) and Lilt (CS21) wherever a kept variant fits the content.
 *   Pre-drive check · At a glance                       -> problem-13     ProblemV13 (four number cards)
 *   Route survey    · One household, two vehicles       -> profile-13     ProfileV13 (no wash)
 *                   · Four numbers that set the brief   -> problem-15     ProblemV15 (no wash)
 *   Waypoints       · Eleven references                 -> inspiration-09 InspirationV09 (reused from Keel, the board's Veer version: reference, then the screen it became)
 *   The trip        · Fourteen stops (one block)        -> timeline-14    TimelineV14 (reused from ACR, the board's phone version)
 *   Pit stops       · The decisions                     -> decisions-04   DecisionsV04 (reused from CC, phone with the part ringed)
 *   Spec sheet      · Foundations (one block)           -> system-06      SystemV06 (reused from Keel)
 *                   · Components                        -> Components, live, in the variants' white card (SystemLive)
 *   Battery report  · The report                        -> limits-16      LimitsV16 (reused from Lilt)
 *   Next charge     · Targets                           -> results-12     ResultsV12
 *                   · Demo                              -> timeline-05    TimelineV05 (reused from CC)
 *                   · Challenges and compromises        -> limits-07      LimitsV07 (reused from CC)
 *                   · What I would test next            -> limits-05      LimitsV05 (reused from ACR)
 *   Shell (v10 prop): opening-10, headings-05, prev/next cards, as CS18.
 */
import type { CSSProperties } from 'react'
import { ConceptStudy, type Section } from './ConceptStudy.tsx'
import { Components } from '../components/case-kit/LiveSystem.tsx'
import type { Ref, Tokens } from '../components/case-kit/types.ts'
import { HOUSE } from '../components/veer-kit/VeerKit.tsx'
import { ProblemV13, ProblemV15 } from '../components/variants/Problem.tsx'
import { ProfileV13 } from '../components/variants/Profile.tsx'
import { InspirationV09 } from '../components/variants/Inspiration.tsx'
import { TimelineV05, TimelineV14 } from '../components/variants/Timeline.tsx'
import { DecisionsV04 } from '../components/variants/Decisions.tsx'
import { SystemLive, SystemV06 } from '../components/variants/System.tsx'
import { LimitsV05, LimitsV07, LimitsV16, Sketch } from '../components/variants/Limits.tsx'
import { ResultsV12 } from '../components/variants/Results.tsx'
import data from './case-data/veer.json'
import boxes from './case-data/veer-boxes.json'

/** Veer (VoltDrive): freelance client project under NDA, written up like a trip log (pre-drive check, route survey, waypoints, the trip, pit stops,
 *  detours, spec sheet, battery report, next charge). veer.json comes from p6-prototype/case_assets.py; the rings are
 *  measured from the prototype (veer-boxes.json). No review-round quotes. */
const BASE = '/case-study-22'
const P = 'veer'
const AUTO = ['auto']
const REFS = data.refs as Ref[]
const TOKENS = data.tokens as Tokens
const BOXES = boxes as Record<string, { n: number; x: number; y: number; w: number; h: number }[]>
// shortcut: not deployed yet; this is the planned address, deploy before the page is published.
const PROTOTYPE = 'https://veer-ev.vercel.app'
const img = (name: string, alt: string) => ({ src: `${BASE}/${name}.webp`, alt })

const SURVEY = [
  { icon: 'plug', value: '1 in 5', text: 'public charging attempts fail', chart: { dots: [1, 5] as [number, number] }, src: 'Consumer Reports and Harvard Business School studies', does: 'Every pin and station card says whether drivers charged there in the last hour, or reported it down.' },
  { icon: 'car', value: '88', unit: '%', text: 'of Indian car owners worry more about a working charger than about range', chart: { bar: 88 }, src: 'Park+ owner survey', does: 'Live check-ins replace the usual “last used” list, and a down charger can’t be reserved or sent to the car.' },
  { icon: 'wallet', value: '17–20', text: 'charging apps an Indian owner juggles, each with its own wallet', chart: { grid: [17, 20] as [number, number] }, src: 'Acko Drive, citing the 2025 India Charging Report', does: 'Link the brand and charger apps once at setup, then pay and collect vouchers in one place.' },
  { icon: 'battery', value: '7 in 10', text: 'owners check range and charging in the app at least every other drive', chart: { dots: [7, 10] as [number, number] }, src: 'J.D. Power 2026 EV app report', does: 'Range and today’s plan lead the home screen, with one line that says whether today works.' },
]

const STOPS = [
  { name: 'Setup', icon: 'link', img: ['welcome', 'welcome-plan'], text: 'Link the brand apps for the car and the scooter, plus the charger networks you already use. Then pick a plan: Solo is free, Household covers both vehicles.' },
  { name: 'Overview', icon: 'home', img: ['home', 'home-scooter'], text: 'Range and today’s plan first. For the car, “You’re good for today”. Switch to the scooter and it says it’s 7 km short, with Plan a charge right there.' },
  { name: 'Stations', icon: 'map', img: ['map'], text: 'Every network on one dark map. Each pin carries its free plug count; grey means drivers reported it down, amber means maintenance.' },
  { name: 'Station', icon: 'plug', img: ['station', 'station-more'], text: 'Is it working right now? Live check-ins from drivers, how busy it gets by the hour, the plugs, and what this much charge will cost here.' },
  { name: 'Reviews', icon: 'star', img: ['station-reviews'], text: 'The rating, how it splits across five to one stars, and reviews that name the car and the plug they used.' },
  { name: 'New trip', icon: 'route', img: ['newtrip', 'checking'], text: 'Add up to four points or pick a recent place, then Check this trip. Veer counts the chargers on the way while it works it out.' },
  { name: 'Trip check', icon: 'checklist', img: ['trip-scooter'], text: 'The battery at every point and one line: feasible with one 15 minute charge, at a charger that works. Send it to the scooter.' },
  { name: 'Charging', icon: 'bolt', img: ['charge'], text: 'A big percent, a cell bar that fills, and the power curve that tapers near 80%. The cost and kWh count up as it charges.' },
  { name: 'Battery', icon: 'battery', img: ['battery'], text: 'A year of capacity readings, compared with the same model, and how many years until the 70% floor. One button shares a signed report with a buyer.' },
  { name: 'History', icon: 'clock', img: ['history'], text: 'This week’s charging, home inside public, then every session. Tap one for its receipt.' },
  { name: 'Receipt', icon: 'receipt', img: ['receipt'], text: 'Payment success with the session facts, the charging bars, and a breakdown with GST and the platform fee for office claims.' },
  { name: 'Vouchers', icon: 'wallet', img: ['wallet'], text: 'One household card that works at every linked charger, and electron vouchers you swipe left to use.' },
  { name: 'Rewards', icon: 'medal', img: ['loyalty'], text: 'A tier for good charging habits, like stopping at 80% and charging off-peak, plus a streak and a referral code.' },
  { name: 'Settings', icon: 'settings', img: ['settings'], text: 'What’s new and link more apps sit on top, then profile, payment, rewards, history, addresses and notifications.' },
]
const stopText = (name: string) => STOPS.find((s) => s.name === name)!.text

const DECISIONS = [
  { screen: 'home', n: 1, icon: 'car', title: 'Both vehicles, one switch', text: 'Indian homes often have an electric car and an electric scooter, each with its own brand app. One switch flips every screen between them.', from: 'the research, drawn as Electrys’ segmented control' },
  { screen: 'home', n: 2, icon: 'battery', title: 'Range first, split by today', text: 'Kilometres and percent lead. The bar splits today’s trips out of the battery, so you can see what each one costs.', from: 'Mahindra Me4U’s home and Electrys’ battery-usage bar' },
  { screen: 'home', n: 3, icon: 'check', title: 'One answer for the day', text: 'Veer checks today’s plan against the range and keeps a 10 km cushion. When it’s short, it says by how much and offers to plan a charge.', from: 'Ather’s contextual cards' },
  { screen: 'map', n: 4, icon: 'pin', title: 'Pins that say if it works', text: 'A pin shows the free plug count, not just a location. Grey is reported down, amber is maintenance, so you never drive to a dead charger.', from: 'Electrys’ map and PlugShare’s check-ins' },
  { screen: 'station', n: 5, icon: 'users', title: 'Live check-ins, not “last used”', text: 'Who charged here in the last hours, and whether it worked. This is the top fear in the research, so it sits high on the screen.', from: 'PlugShare, replacing Electrys’ last-used list' },
  { screen: 'trip', n: 7, icon: 'route', title: 'Feasible, in one line', text: 'Worked out from your vehicle’s last 30 rides, not the brochure range. If a stop is needed, it’s at a charger drivers say is working.', from: 'Ather’s trip check' },
  { screen: 'battery', n: 8, icon: 'chart', title: 'Health as a year, not a number', text: 'Owners don’t trust the single number on the dashboard. A dot per reading for a year shows the trend, and weak readings stand out in red.', from: 'Electrys’ battery-capacity grid' },
  { screen: 'history', n: 6, icon: 'receipt', title: 'Every rupee, with a receipt', text: 'Home and public sessions in one list, with what each one cost. Each opens a receipt with GST and fees for office claims.', from: 'Electrys’ receipt and history' },
]


// ---- data for the variants, all from this case study (this file, veer.json, VeerKit's HOUSE, public/case-study-22) ----
const GROUP_ICON: Record<string, string> = { Overview: 'home', Stations: 'map', Trips: 'route', 'Charging and battery': 'battery', Payments: 'receipt', Setup: 'link' }
// the Veer screen each reference became, ringed where a pit stop names that reference as its source
const REF_SHOT: Record<string, [string, number?]> = {
  'electrys-overview': ['home', 2], 'mahindra-home': ['home', 2], 'ather-cards': ['home', 3], 'electrys-map': ['map', 4], 'plugshare-checkins': ['station', 5],
  'electrys-trip': ['newtrip'], 'ather-trip': ['trip', 7], 'electrys-charging': ['battery', 8], 'electrys-receipt': ['receipt'], 'electrys-onboarding': ['welcome'], 'electrys-kit': ['home'],
}
const became = (r: Ref) => [...new Set(r.usedIn.map((u) => u.screen))].map((s) => `${s} · ${r.usedIn.filter((u) => u.screen === s).map((u) => u.part).join(', ')}`).join('; ')

const REPORT = [
  { tag: 'Built', icon: 'mobile', t: 'Thirteen screens', p: 'Every screen in the flow, each reachable from the tab bar or a button, with a 15-step guided tour.' },
  { tag: 'Built', icon: 'car', t: 'Car and scooter', p: 'The switch re-runs Overview, the trip check, charging and battery for each vehicle.' },
  { tag: 'Built', icon: 'route', t: 'Trip check maths', p: 'Range per percent, a 10% arrival floor and a 20% top-up, the way the screen explains it.' },
  { tag: 'Simulated', icon: 'pulse', t: 'Live data', p: 'Chargers, check-ins, prices and the battery readings are demo data. The charging session counts up on a timer.' },
  { tag: 'Simulated', icon: 'card', t: 'Linked apps and payment', p: 'Link, Reserve, Tap and Send to car show a message. Nothing connects to a real brand app or wallet.' },
  { tag: 'Not built', icon: 'scooter', t: 'Bluetooth for the scooter', p: 'The scooter apps’ biggest complaint. It needs a real device to design properly.' },
  { tag: 'Not built', icon: 'shield', t: 'Theft alerts and roadside help', p: 'SOS only explains what it would do.' },
]
const TAG_ICON: Record<string, string> = { Built: 'check', Simulated: 'loop', 'Not built': 'minus' }

const chapters = [
  { name: 'Pre-drive check', detail: 'Veer at a glance', id: 'vr-summary' },
  { name: 'Route survey', detail: 'Two vehicles, and what owners fear', id: 'vr-survey' },
  { name: 'Waypoints', detail: 'Eleven references, shown openly', id: 'vr-waypoints' },
  { name: 'The trip', detail: 'Every screen, stop by stop', id: 'vr-trip' },
  { name: 'Pit stops', detail: 'Eight decisions, explained', id: 'vr-pits' },
  { name: 'Spec sheet', detail: 'Colour, type and parts', id: 'vr-spec' },
  { name: 'Battery report', detail: 'What is real, simulated or not built', id: 'vr-report' },
  { name: 'Next charge', detail: 'Targets and next tests', id: 'vr-next' },
]

const sections: Section[] = [
  {
    id: 'vr-survey',
    label: 'Route survey',
    title: 'Range isn’t the worry. Chargers are.',
    lead: 'I read owner reviews of Indian car and scooter apps, and reports on charging in India and the US. A scooter rider does about 30 km a day, so range is mostly solved. The fear is reaching a charger that doesn’t work.',
    blocks: [
      { title: 'One household, two vehicles', icon: 'users', text: 'Many Indian homes now have an electric car and an electric scooter, each with its own brand app and its own worries.', ratios: AUTO, figure: (
        <ProfileV13 p={P} rows={HOUSE.map(([label, car, scooter]) => ({ label, values: [car, scooter] }))}
          foot="Summarised from owner reviews of Indian car and scooter apps on the Play Store and App Store, December 2026."
          sides={[
            { icon: 'car', label: 'Car', image: img('home', 'Overview for the car: “You’re good for today”') },
            { icon: 'scooter', label: 'Scooter', image: img('home-scooter', 'Overview: the scooter is short by 7 km today, with a button to plan a charge') },
          ]} />
      ) },
      { title: 'Four numbers that set the brief', icon: 'chart', text: 'Each one became a part of the app.', ratios: AUTO, figure: <ProblemV15 p={P} doesLabel="What Veer does" cards={SURVEY} /> },
    ],
  },
  {
    id: 'vr-waypoints',
    label: 'Waypoints',
    title: 'Electrys’ look, Ather’s and Me4U’s sense',
    lead: 'The look comes from Electrys, an EV charging shot on Behance; the sense comes from Ather’s trip check and Mahindra Me4U’s home. PlugShare filled the one gap: knowing a charger works before you go.',
    blocks: [
      { title: 'Eleven references', icon: 'images', text: 'Pick a reference to see it beside the Veer screen it became, and what I took from it.', ratios: AUTO, figure: (
        <InspirationV09 p={P} product="Veer" label="Eleven references" pairs={REFS.map((r) => {
          const [screen, n] = REF_SHOT[r.id], part = r.usedIn.length ? became(r) : 'The look of every screen'
          return { app: `${r.app.replace(' (Behance)', '')} · ${r.group}`, icon: GROUP_ICON[r.group] ?? 'palette', idea: r.take, became: part,
            ref: img(`refs/${r.id}`, `${r.app} reference: ${r.take}`), result: img(screen, `What it became in Veer: ${part}`), box: n ? BOXES[screen].find((b) => b.n === n) : undefined }
        })} />
      ) },
    ],
  },
  {
    id: 'vr-trip',
    label: 'The trip',
    title: 'From setup to a receipt',
    lead: 'Real captures of the coded prototype, in the order an owner meets them. Pick any stop on the route.',
    // timeline-14 carries the block's title and words in its own head, so it is the chapter's only block.
    blocks: [{ title: '', text: '', ratios: AUTO, figure: (
      <TimelineV14 p={P} title="Fourteen stops" small="Thirteen screens plus the reviews tab, with the states that matter, like the scooter falling short."
        action={<span className="a-pill line">Pick a stop</span>}
        stops={STOPS.map((s) => {
          const phones = s.img.map((m, j) => img(m, `${s.name}${s.img.length > 1 ? `, state ${j + 1}` : ''}`))
          return { title: s.name, icon: s.icon, text: s.text, phones, image: phones[0], win: s.name, screen: `${s.img.length} ${s.img.length > 1 ? 'screens' : 'screen'}` }
        })} />
    ) }],
  },
  {
    id: 'vr-pits',
    label: 'Pit stops',
    title: 'Eight decisions, explained',
    lead: 'Each decision is ringed on the real screen, with why it works that way and where the idea came from.',
    blocks: [
      { title: 'The decisions', icon: 'note', text: 'The ring positions are measured from the prototype, not drawn by hand.', ratios: AUTO, figure: (
        <DecisionsV04 p={P} phone notes={DECISIONS.map((d) => ({ icon: d.icon, title: d.title, text: d.text, from: `From ${d.from}`, win: d.screen,
          image: img(d.screen, `${d.title}, ringed on the ${d.screen} screen`), box: BOXES[d.screen].find((b) => b.n === d.n) }))} />
      ) },
    ],
  },
  {
    id: 'vr-spec',
    label: 'Spec sheet',
    title: 'Electrys’ system, measured',
    lead: 'Every value is measured from the Electrys shots and lives as a token in the prototype’s stylesheet. The light theme swaps the values, never the names.',
    blocks: [
      // system-06 carries the block's title and words in its own head.
      { title: '', text: '', ratios: AUTO, figure: (
        <SystemV06 p={P} title="Foundations"
          small="Black screens, flat cards, one violet-to-pink gradient for the main action and green only for charging and working chargers. Satoshi for every word and number, with tabular figures so numbers don’t jump."
          colours={TOKENS.colors.flatMap((g) => g.items).map((c) => ({ name: c.name, hex: c.hex, use: c.use }))}
          type={TOKENS.type.map((t) => ({ name: t.name, size: t.size, line: t.lh, weight: t.weight, family: TOKENS.fonts?.body ?? 'Satoshi' }))}
          shapes={TOKENS.radius.map((r) => ({ name: r.name, px: r.px, use: '' }))} space={TOKENS.space} spaceNote="Spacing scale, in px" />
      ) },
      { title: 'Components', icon: 'puzzle', text: 'The parts of Veer, working: the main button, charger status, filter chips, the station tabs, how a charge went, plug types, the tab bar and search.', ratios: AUTO, figure: (
        <SystemLive p={P}>
          <Components tokens={TOKENS} copy={{
            button: ['Start charging', 'Starting', 'Reserve'],
            status: [['success', 'Working'], ['running', 'Busy'], ['failed', 'Down'], ['needs-review', 'Maintenance']],
            chips: [['All', 5], ['Near me', 3], ['The best', 2]],
            tabs: ['General', 'Reviews', 'Popular time'],
            verdict: [['circle-check', 'Charged', 'success'], ['circle-minus', 'Slow', 'needs-review'], ['circle-x', 'Didn’t work', 'failed']],
            checks: ['CCS2 fast', 'Type 2', 'Home socket'],
            nav: [['house', 'Overview', 0], ['activity', 'Charging', 1], ['layers', 'Stations', 0], ['clock', 'History', 0]],
            search: 'Search stations or areas',
            meta: [['clock', '46 min'], ['users', 'Household']],
          }} />
        </SystemLive>
      ) },
    ],
  },
  {
    id: 'vr-report',
    label: 'Battery report',
    title: 'What’s real, and what isn’t yet',
    lead: 'Like a battery health report, an honest one: what works in the prototype, what is faked with demo data, and what isn’t built.',
    blocks: [
      { title: 'The report', icon: 'checklist', text: 'Everything you can tap works, but the data behind it is invented.', ratios: AUTO, figure: (
        <LimitsV16 p={P} ring={{ icon: 'check', title: 'The prototype', label: 'Built', value: REPORT.filter((x) => x.tag === 'Built').length, of: REPORT.length, rest: 'Simulated or not built' }}
          rows={REPORT.map((x) => ({ icon: x.icon, title: x.t, text: x.p, pill: { icon: TAG_ICON[x.tag], text: x.tag, ac: x.tag === 'Built' } }))} />
      ) },
    ],
  },
]

export function CaseStudy22() {
  return (
    <ConceptStudy
      title="Veer"
      summary="EV owners don’t fear range; they fear reaching a charger that doesn’t work. Veer is one app for a household’s electric car and scooter: is today OK, which charger actually works, will this trip make it, and can I trust the battery."
      meta={['Freelance client project, NDA', '2025–2026, consumer mobile, India']}
      prototype={PROTOTYPE}
      theme={{ '--q-metric': '#EFE7FE', '--cs-next': '#7A2FE6', '--cs-next-hover': '#6624C8' } as CSSProperties}
      hero={
        // same three-phone hero layout as Lilt (case-v10.css .lt-hero)
        <div className="lt-hero">
          <img src={`${BASE}/home-scooter.webp`} width={780} height={1688} alt="Overview: the scooter is short by 7 km today, with a button to plan a charge" />
          <img src={`${BASE}/map.webp`} width={780} height={1688} alt="Stations: chargers on a dark map, each pin with its free plug count" />
          <img src={`${BASE}/charge.webp`} width={780} height={1688} alt="Charging details: 65% and the power curve" />
        </div>
      }
      role="Solo product designer on a freelance client project under NDA, with the visuals rebuilt for this portfolio: research, references, flows, UI and the coded prototype with a guided tour. Built straight in code without Figma. Tools: Behance, Play Store and App Store screens, and Claude Code, plus a capture script that measures the prototype for this case study."
      v10={{ p: P, heroLabel: 'Veer · Overview, Stations and Charging',
        tools: [{ logo: 'behance', label: 'Behance' }, { logo: 'googleplay', label: 'Play Store' }, { logo: 'appstore', label: 'App Store' }, { logo: 'claude', label: 'Claude Code' }],
        icons: { glance: 'chart', targets: 'target', demo: 'play', compromises: 'alert', next: 'test' } }}
      glance={{ summary: 'The trip in four numbers.', bento: (
        <ProblemV13 p={P} cards={[
          { icon: 'mobile', label: 'Screens', value: '13', unit: 'in one flow', on: 13, foot: 'Every one in dark and light' },
          { icon: 'route', label: 'Guided tour', value: '15', unit: 'steps', on: 15, foot: 'Spotlights each part in order' },
          { icon: 'images', label: 'References', value: '11', unit: 'apps and shots', on: 11, foot: 'Electrys, Ather, Me4U, PlugShare' },
          { icon: 'chat', label: 'Review rounds', value: '4', unit: 'in two days', on: 4, foot: 'Each one in Detours' },
        ]} />
      ) }}
      chapters={chapters}
      sections={sections}
      outcome={{
        lead: 'Veer is live with the client’s users. Its next charge is real charger data, then a week of trip logs from owners.',
        targets: (
          <ResultsV12 p={P} cards={[
            { icon: 'plug', pill: '14 days', label: 'Target: dead-charger trips', value: '0', unit: 'per owner', viz: { days: 14 }, foot: 'Log every public charge for two weeks' },
            { icon: 'eye', pill: '5 states', label: 'Target: verdict read right', value: '9', unit: 'of 10', viz: { homes: ['eye', 9, 10] }, foot: 'Five Overview states, five seconds each' },
            { icon: 'grid', pill: 'not 3 or more', label: 'Target: apps opened', value: '1', unit: 'app', viz: { cmp: ['3+', '1', 33] }, foot: 'Count apps used in a week, before and after' },
            { icon: 'home', pill: '2 weeks', label: 'Pilot', value: '10', unit: 'households', viz: { homes: ['home', 10, 10] }, foot: 'Car and scooter homes, two weeks', footIcons: ['car', 'scooter'] },
          ]} />
        ),
        demo: 'The prototype runs every flow: set up, check today for both vehicles, find a working charger, plan a trip, watch it charge, read the battery report and open a receipt. A 15-step guided tour walks through it.',
        compromises: 'Three choices that trade something away.',
        figures: {
          demo: (
            <TimelineV05 p={P} cta={{ href: PROTOTYPE, text: 'Try the live prototype' }}
              facts={[{ icon: 'mobile', label: 'Screens', value: '13' }, { icon: 'route', label: 'Guided tour', value: '15 steps' }]}
              steps={[
                { icon: 'scooter', image: img('home-scooter', 'See the scooter is short today'), title: 'See the scooter is short today', text: stopText('Overview') },
                { icon: 'map', image: img('map', 'Find a charger that works'), title: 'Find a charger that works', text: stopText('Stations') },
                { icon: 'checklist', image: img('trip-scooter', 'Check the trip'), title: 'Check the trip', text: stopText('Trip check') },
                { icon: 'bolt', image: img('charge', 'Watch it charge'), title: 'Watch it charge', text: stopText('Charging') },
              ]} />
          ),
          compromises: (
            <LimitsV07 p={P} lead={{ icon: 'alert', label: 'Trade-offs', value: '3', unit: '' }} cards={[
              { icon: 'moon', pill: { icon: 'sun', text: 'Light theme' }, title: 'Dark first', text: 'Electrys is a dark look, so every screen was tuned in dark. The light theme came after review and its colours are checked less carefully.' },
              { icon: 'image', pill: { icon: 'type', text: 'Letter tiles' }, title: 'No real brand logos', text: 'Mahindra, Ather and the charger networks appear as names on letter tiles. A real product would need partnerships first.' },
              { icon: 'edit', pill: { icon: 'doc', text: 'No design file' }, title: 'Built without Figma', text: 'Faster to review on a real phone, but there is no design file for a developer to inspect yet.' },
            ]} />
          ),
          next: (
            <LimitsV05 p={P} icon="test" title="" small="" cards={[
              { icon: 'plug', pill: { icon: 'route', text: 'Step 1' }, title: 'Real charger data', text: 'Connect one network’s live status and test whether check-ins from drivers agree with it.', sketch: Sketch.steps(3, 0) },
              { icon: 'scooter', pill: { icon: 'route', text: 'Step 2' }, title: 'Scooter Bluetooth', text: 'Design pairing and the “why isn’t it connected” state on a real scooter, the scooter apps’ top complaint.', sketch: Sketch.steps(3, 1) },
              { icon: 'users', pill: { icon: 'route', text: 'Step 3' }, title: 'Two weeks with ten households', text: 'A diary study with car-and-scooter homes in Bengaluru: does the verdict change when they leave, and do they stop opening other apps?', sketch: Sketch.steps(3, 2) },
            ]} />
          ),
        },
        next: 'Three things, in order, before Veer meets a real household.',
      }}
    />
  )
}
