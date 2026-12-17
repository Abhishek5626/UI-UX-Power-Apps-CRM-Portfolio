/*
 * Variant map: round-10 kept variants (taste/rounds/round-10), as components in src/components/variants/.
 * Picked to differ from Agent Control Room (CS18) wherever a kept variant fits the content.
 *   Overview      · At a glance                    -> results-08     ResultsV08
 *   8:42          · Maya and Daniel (one block)    -> profile-09     ProfileV09
 *   (rules of the room folded into the brief's text block)
 *   8:43          · The pick sheets                -> compared-15    ComparedV15
 *                 · What the research said         -> problem-05     ProblemV05
 *                 · Three treatment options        -> compared-10    ComparedV10
 *   8:50          · The three screens of the story -> decisions-02   DecisionsV02
 *   9:05          · Daniel's morning               -> timeline-04    TimelineV04
 *   After 9:05    · all four screens (one block)   -> decisions-04   DecisionsV04
 *   Eye test      · The chart                      -> system-07      SystemV07 (contrast checker)
 *   Lab report    · Results                        -> system-14      SystemV14
 *                 · A small front desk             -> MiniDesk, live, in the variants' white card (SystemLive)
 *   Outcome       · Targets                        -> results-05     ResultsV05
 *                 · Demo                           -> timeline-05    TimelineV05
 *                 · Compromises + test next        -> limits-03      LimitsV03 (under "What I would test next")
 *   Shell (v10 prop): opening-10, headings-05, prev/next cards, as CS18.
 */
import type { CSSProperties } from 'react'
import { ConceptStudy, type Section } from './ConceptStudy.tsx'
import type { CaseData, Screen } from '../components/case-kit/types.ts'
import { MiniDesk, type Moment, type Option } from '../components/clinic-kit/ClinicKit.tsx'
import SHEETS from '../components/clinic-kit/sheets.json'
import { R05, ResultsV05, ResultsV08 } from '../components/variants/Results.tsx'
import { ProfileV09 } from '../components/variants/Profile.tsx'
import { LimitsV03 } from '../components/variants/Limits.tsx'
import { ComparedV10, ComparedV15 } from '../components/variants/Compared.tsx'
import { ProblemV05 } from '../components/variants/Problem.tsx'
import { DecisionsV02, DecisionsV04, type Pin } from '../components/variants/Decisions.tsx'
import { TimelineV04, TimelineV05 } from '../components/variants/Timeline.tsx'
import { SystemLive, SystemV07, SystemV14 } from '../components/variants/System.tsx'
import json from './case-data/clinic-copilot.json'

/** Clinic Copilot (CareLink): freelance client project under NDA, told problem -> users -> decisions -> flow. No invented events or metrics. Source: portfolio-outreach/p2-prototype. */
const data = json as CaseData
// cliniccopilot.vercel.app is someone else's live product; ours deploys to its own project
const PROTOTYPE = 'https://clinic-copilot-concept.vercel.app'
const BASE = '/case-study-19'

const DIRECTIONS: Option[] = [
  { name: 'File it automatically', idea: 'Copilot writes every field straight into the patient record; staff fix mistakes later.', good: 'No clicks at all for the front desk.', bad: 'A misread insurance ID turns into a denied claim weeks later.' },
  { name: 'Book by text chat', idea: 'A bot texts the patient and books the visit through a conversation.', good: 'Feels personal, and needs no screen at the clinic.', bad: 'Slow back-and-forth, and easy to misunderstand a date.' },
  { name: 'Check, then link', idea: 'Staff settle only the fields Copilot is unsure of, then the patient books from a link.', good: 'A person checks 2 of 14 fields, and the patient picks their own time.', bad: 'Needs a confidence score per field, and a booking page with no login.', chosen: true },
]

const MORNING: Moment[] = [
  { t: '8:42', title: 'The fax lands', text: 'Copilot has already read it: 14 fields filled, 12 it is sure of, 2 it needs a person for. Daniel sits in Needs your review.', img: 'design-inbox', alt: 'The referral inbox with Daniel Reyes selected and Copilot’s summary flagging two fields' },
  { t: '8:50', title: 'Maya checks what is unsure', text: 'Hovering a field outlines where it came from on the fax. The smudged member ID digit is shown up close with both readings.', img: 'shot-source', alt: 'The fax check: the phone number outlined on the faxed page while Copilot asks about a smudged digit' },
  { t: '9:02', title: 'All 14 fields checked', text: 'Send booking link stays locked until both digits are settled, so nothing unchecked reaches the patient.', img: 'shot-ready', alt: 'All 14 fields checked and Send booking link enabled' },
  { t: '9:03', title: 'Daniel books from a text', text: 'No app, no account. His therapist, his insurance and mornings first, because the fax said he prefers them.', img: 'shot-phone', alt: 'The booking link on a phone next to the text message, with Thursday and 9:10 AM selected' },
  { t: '9:05', title: 'Booked, without a phone call', text: 'Back at the desk, Daniel moves to Booked and the activity log records who checked what.', img: 'shot-closed', alt: 'The board after booking: Daniel in Booked and the activity log showing each step' },
]

// Why each picked reference was chosen, in my own words from the pick.
const PICKS: Record<string, string> = {
  P2: 'When clicked on a list item it opens a sliding drawer with the patient’s details.',
  P3: 'This can be the screen that comes up when the Patients tab is clicked.',
  S3: 'I really like the big images of people, which could be today’s patients.',
  S5: 'One row per therapist across the week, together with S3.',
  F6: 'The background in the fax container; fax and details take 50% of the screen each.',
  I2: 'The weekly recap, together with I3.',
  I3: 'Calm columns with one big number each.',
}

const chapters = [
  { name: 'Overview', detail: 'Referrals lost between fax and phone', id: 'cc-overview' },
  { name: 'The brief', detail: 'What they asked, what was broken', id: 'cc-fax' },
  { name: 'Trade-offs', detail: 'Three options, and why one', id: 'cc-choose' },
  { name: 'Every part has a reason', detail: 'Pins on the real screens', id: 'cc-parts' },
  { name: 'One referral', detail: 'Fax to booked in 23 minutes', id: 'cc-morning' },
  { name: 'The rest of the desk', detail: 'Patients, schedule, faxes, insights', id: 'cc-day' },
  { name: 'An eye test', detail: 'Readable at eighty', id: 'cc-eye' },
  { name: 'Lab report', detail: 'Tokens and working parts', id: 'cc-lab' },
  { name: 'Outcome', detail: 'Targets, limits, next tests', id: 'cc-outcome' },
]

const shot = (name: string, alt: string) => <img className="cs-media ac-shot" src={`${BASE}/${name}.webp`} width={2000} height={1250} alt={alt} loading="lazy" />
const img = (name: string, alt: string) => ({ src: `${BASE}/${name}.webp`, alt })
const AUTO = ['auto']
const P = 'clinic'

// ---- data for the variants, all from this case study (this file, clinic-copilot.json, sheets.json) ----
// The circled picks on each sheet, and the screen each sheet became.
const SHEET_META: Record<string, { icon: string; became: string }> = {
  Patients: { icon: 'users', became: 'Patients, and their record' },
  Schedule: { icon: 'calendar', became: 'Schedule, face first' },
  Faxes: { icon: 'fax', became: 'Faxes, half and half' },
  Insights: { icon: 'chart', became: 'Insights, as sample data' },
}
const SHEET_LIST = Object.entries(SHEETS as Record<string, { n: string; app: string; id: string; take: string; w: number; h: number }[]>).map(([label, refs]) => ({
  label, ...SHEET_META[label],
  refs: refs.map((r) => ({ n: r.n, app: r.app, take: r.take, src: `${BASE}/sheet/${r.id}.webp`, w: r.w, h: r.h, why: PICKS[r.n] })),
}))

// Pins for "Every part has a reason": one per numbered part, on the left edge of the part at mid-height (as the old figure).
const PART_ICONS: Record<string, string[]> = { inbox: ['window', 'layers', 'list', 'docs', 'pie'], review: ['eye', 'list', 'zoom', 'send'], book: ['chat', 'user', 'calendar', 'clock', 'check'] }
const pinsOf = (s: Screen): Pin[] =>
  [...new Set(s.boxes.map((b) => b.n))].sort((a, b) => a - b).map((n, k) => {
    const bs = s.boxes.filter((b) => b.n === n), note = s.notes.find((x) => x.n === n)!
    const x = Math.min(...bs.map((b) => b.x)), y = Math.min(...bs.map((b) => b.y)), h = Math.max(...bs.map((b) => b.y + b.h)) - y
    const ref = data.refs.find((r) => r.id === bs[0].ref)
    return { n, x: x + 1.2, y: y + h / 2, icon: PART_ICONS[s.key]?.[k] ?? 'pin', title: note.what, text: note.why, from: note.from, ref: ref ? { src: `${BASE}/refs/${ref.id}.webp`, alt: `Reference from ${ref.app}` } : undefined }
  })
const PART_SCREENS = data.screens.map((s) => ({ label: s.label, win: `Clinic Copilot · ${s.label}`, image: { src: s.design, alt: s.label }, phone: s.frame[0] < 600, pins: pinsOf(s) }))

const MORNING_ICONS = ['fax', 'search', 'checklist', 'mobile', 'check']
const colors = data.tokens.colors.flatMap((g) => g.items)
const hex = (name: string) => colors.find((c) => c.name === name)!.hex
const sw = (name: string) => ({ name, hex: hex(name) })

const DAY = [
  { icon: 'users', title: 'Patients, and their record', text: 'Each patient is a card with who referred them, their insurance, the next visit and a thin line for how far through their sessions they are. Clicking a card slides in their record: details, Copilot’s summary and the referral fax itself.', from: 'From Workable and Time2book', win: 'Clinic Copilot · Patients', image: img('shot-panel', 'The patient panel over the list: nine details, the Copilot summary and the referral fax as the report') },
  { icon: 'calendar', title: 'Schedule, face first', text: 'The day opens with the people coming in, in order, with a ring on whoever is in the room now. Below, the week shows each therapist’s visits. Clicking a visit shows who it is and lets Maya check them in.', from: 'From Fresha and Workable', win: 'Clinic Copilot · Schedule', image: img('shot-schedule', 'The schedule: today’s patients as big faces, the week grid, and a visit card open for Daniel at 9:10') },
  { icon: 'fax', title: 'Faxes, half and half', text: 'The fax takes half the screen on a tinted ground, and what Copilot read takes the other half, with unsure fields in amber. Settling them on the check screen turns them green here too.', from: 'From Mercury', win: 'Clinic Copilot · Faxes', image: img('shot-faxes', 'The fax screen: what Copilot read on the left, the faxed pages on a tinted ground on the right') },
  { icon: 'chart', title: 'Insights, as sample data', text: 'Three columns answer three questions: how many referrals came in, how many got booked and why the rest stall, and how often Copilot read a field right. The numbers are sample data and labelled so on screen.', from: 'From Mercury and Monarch', win: 'Clinic Copilot · Insights', image: img('shot-insights', 'Insights: a weekly recap, then referrals, bookings and Copilot accuracy in three columns, labelled sample data') },
]

const sections: Section[] = [
  {
    id: 'cc-fax',
    label: 'The brief',
    title: 'Reading the fax was the easy part. The phone was the problem.',
    lead: 'A referral arrives by fax, someone retypes it, then someone phones the patient until they pick up. Every step is manual, and every step can go wrong. The referral is most often lost after the fax is read: between the fax tray and the first phone call that books the visit.',
    blocks: [
      { title: 'Reading the fax, or booking the visit', icon: 'search', text: 'Reading a fax saves a few minutes of typing. A referral that never becomes a booked visit is care that never happens. So the design covers the whole way from fax to booked visit, not just fax to text.', ratios: AUTO, figure: (
        <ProblemV05 p={P} sides={[
          { title: 'Reading the fax', small: 'Fax to text', stack: ['doc', 'doc'], rows: [{ icon: 'fax', text: 'Turn faxes into typed records' }, { icon: 'clock', text: 'Save the desk some typing' }] },
          { title: 'Booking the visit', small: 'Fax to booked visit', stack: ['checklist'], rows: [
            { icon: 'phone', text: 'Several calls to reach each patient' },
            { icon: 'alert', text: 'One wrong insurance digit means a denied claim weeks later' },
            { icon: 'user', text: 'Referrals with no owner and no status quietly disappear' },
          ] },
        ]} />
      ) },
      // profile-09 carries both people and their words, so it is their only block.
      { title: '', text: '', ratios: AUTO, figure: (
        <ProfileV09 p={P} people={[
          { icon: 'user', title: 'Maya, at the front desk', label: 'Intake coordinator', image: img('design-inbox', MORNING[0].alt),
            text: 'She handles 20 to 30 referrals a day between phone calls and walk-ins. Faxes are blurry, handwriting is worse, and one wrong digit in an insurance ID means a denied claim weeks later.' },
          { icon: 'home2', title: 'Daniel, at home', label: 'Referred for his knee', image: img('shot-phone', MORNING[3].alt),
            text: 'Daniel was told “they will call you” and does not know who “they” are. A referral that is never booked is care that never happens.' },
        ]} />
      ) },
      { title: 'The rules of the room', icon: 'hospital', text: 'Staff stay in control of anything that goes into a medical record. Patients range from teenagers to people in their eighties, many on old phones, so booking cannot need an app, an account or small tap targets. Everything meets WCAG AA.', ratios: [] },
    ],
  },
  {
    id: 'cc-choose',
    label: 'Trade-offs',
    title: 'The fastest option was the riskiest',
    lead: 'Three ways to get a faxed referral to a booked visit, weighed against what a clinic cannot afford: a wrong ID in a medical record, and a patient who never gets booked.',
    blocks: [
      { title: 'Three options, and the one we shipped', icon: 'route', text: 'Filing everything automatically was fastest, but a misread ID goes straight into a record and turns into a denied claim weeks later. Booking by text chat felt personal but was slow and easy to misread. Checking only the fields Copilot is unsure of, then sending a booking link, keeps a person in control and lets the patient pick their own time.', ratios: AUTO, figure: (
        <ComparedV10 p={P}
          options={DIRECTIONS.map((d, k) => ({ name: d.name, icon: ['doc', 'chat', 'link'][k], chosen: d.chosen }))}
          rows={[
            { icon: 'cursor', text: DIRECTIONS[0].good.replace(/\.$/, ''), marks: ['yes', '', ''] },
            { icon: 'heart', text: DIRECTIONS[1].good.replace(/\.$/, ''), marks: ['', 'yes', ''] },
            { icon: 'checklist', text: 'A person checks 2 of 14 fields', marks: ['', '', 'yes'] },
            { icon: 'calendar', text: 'The patient picks their own time', marks: ['', '', 'yes'] },
            ...DIRECTIONS.map((d, k) => ({ icon: 'alert', text: d.bad.replace(/\.$/, ''), marks: [0, 1, 2].map((j) => (j === k ? 'risk' : '')) as ('risk' | '')[] })),
          ]}
          aside={{ text: DIRECTIONS[2].idea, pct: 2 / 14, value: '2', small: 'of 14 fields', label: 'a person checks' }} />
      ) },
      { title: 'What I borrowed from other products', icon: 'images', text: 'For the supporting screens I laid six references per screen on numbered sheets and picked from them. Document tools trust the AI completely or not at all; the useful middle is field by field. The best booking apps answer “who, where, covered?” before “when?”.', ratios: AUTO, figure: <ComparedV15 p={P} sheets={SHEET_LIST} /> },
    ],
  },
  {
    id: 'cc-parts',
    label: '8:50',
    title: 'Every part has a reason',
    lead: 'Each numbered pin marks a part of the real screen. Click one to see the reference it came from and why it is there.',
    blocks: [
      { title: 'The three screens of the story', icon: 'pin', text: 'The inbox where Maya starts, the fax check where she settles two digits, and the booking page Daniel opens on his phone.', ratios: AUTO, figure: <DecisionsV02 p={P} screens={PART_SCREENS} /> },
    ],
  },
  {
    id: 'cc-morning',
    label: 'One referral',
    title: 'From fax to booked in 23 minutes',
    lead: 'Pick a time to follow Daniel’s referral through the morning in the prototype.',
    blocks: [
      { title: 'Daniel’s morning', icon: 'clock', text: 'Five moments, each a real screen from the prototype. The only person who types anything is Daniel, choosing his own time.', ratios: AUTO, figure: (
        <TimelineV04 p={P} win="Clinic Copilot" moments={MORNING.map((m, k) => ({ t: m.t, icon: MORNING_ICONS[k], title: m.title, text: m.text, image: img(m.img, m.alt) }))} />
      ) },
    ],
  },
  {
    id: 'cc-day',
    label: 'The desk',
    title: 'The rest of Maya’s day',
    lead: 'A referral is one moment in a patient’s care. Four more screens cover the rest of the front desk.',
    // decisions-04 carries all four screens and their words, so it is the chapter's only block.
    blocks: [{ title: '', text: '', ratios: AUTO, figure: <DecisionsV04 p={P} notes={DAY} /> }],
  },
  {
    id: 'cc-eye',
    label: 'Eye test',
    title: 'Readable on a fax, usable at eighty',
    lead: 'Clinics serve everyone, so accessibility is the baseline. Every text colour is read here like an eye chart, on the surface it really sits on.',
    blocks: [
      { title: 'The chart', icon: 'eye', text: 'Every text colour passes WCAG AA on its surface. White on the teal button is 6.1:1. The pale teal used for dots and lines fails as text, so it is never used for text.', ratios: AUTO, figure: (
        <SystemV07 p={P} title="Contrast checker" small="Pick a text colour and a surface. Ratios are calculated from the real tokens."
          texts={['text/primary', 'text/secondary', 'text/tertiary', 'surface/card', 'accent/default', 'status/success/fg', 'status/running/fg', 'status/failed/fg', 'status/needs-review/fg', 'accent/muted'].map(sw)}
          surfaces={['surface/page', 'surface/card', 'surface/soft', 'accent/default', 'accent/soft', 'status/success/bg', 'status/running/bg', 'status/failed/bg', 'status/needs-review/bg'].map(sw)}
          start={['text/tertiary', 'surface/page']} sample={['Daniel Reyes · Knee physio', 'Referred for 6 sessions. Prefers mornings.']} />
      ) },
      { title: 'Big, calm targets, never colour alone', icon: 'hand', text: 'On the phone, days are 84 px tall and time slots 56 px, well above the 44 px minimum, and the Book button repeats the chosen time. Every status is a word next to an icon, a full day says Full, and a taken time is struck through, not just greyed out.', ratios: [] },
    ],
  },
  {
    id: 'cc-lab',
    label: 'Lab report',
    title: 'The design system, tested',
    lead: 'The tokens come back like lab results: each colour, size and radius against the range it has to stay in. The prototype reads the same tokens from one file.',
    blocks: [
      { title: 'Results', icon: 'lab', text: 'Plus Jakarta Sans for titles, DM Sans for text and Phosphor icons, so the clinic shares nothing with my other projects. Click a colour result to copy it.', ratios: AUTO, figure: (
        <SystemV14 p={P}
          colours={colors.filter((c) => /^text\/|status\/.*\/fg|accent\/default/.test(c.name)).map((c) => {
            const accent = c.name === 'accent/default'
            return { name: c.name, hex: c.hex, fg: accent ? '#FFFFFF' : c.hex, bg: accent ? c.hex : c.name.includes('status') ? hex(c.name.replace('/fg', '/bg')) : hex('surface/card') }
          })}
          sizes={[
            { icon: 'type', label: 'Body text', px: 14, min: 12 }, { icon: 'doc', label: 'Patient summary', px: 15, min: 14 }, { icon: 'edit', label: 'Field height', px: 40, min: 32 },
            { icon: 'clock', label: 'Time slot (phone)', px: 56, min: 44 }, { icon: 'calendar', label: 'Day button (phone)', px: 84, min: 44 },
          ]} />
      ) },
      { title: 'A small front desk that works', icon: 'cursor', text: 'The parts of the product, wired together instead of laid out on a sheet: a referral row, the two field checks and the send button that stays locked until both are settled. Try it.', ratios: AUTO, figure: <SystemLive p={P}><MiniDesk /></SystemLive> },
    ],
  },
]

export function CaseStudy19() {
  return (
    <ConceptStudy
      title="Clinic Copilot"
      summary="Referrals get lost between the fax machine and the phone. Copilot reads the fax, a person checks only what it is unsure of, and the patient books from a text link, so no referral waits on a phone call."
      meta={['Freelance client project, NDA', '2025–2026, healthcare']}
      prototype={PROTOTYPE}
      theme={{ '--q-metric': '#E3F1EE', '--cs-next': '#1F7A68', '--cs-next-hover': '#17614F' } as CSSProperties}
      hero={shot('shot-source', MORNING[1].alt)}
      role="Solo product designer on a freelance client project under NDA, with the visuals rebuilt for this portfolio: research, flows, UI, accessibility, the design tokens and the coded prototype."
      v10={{ p: P, heroLabel: 'Clinic Copilot · Fax check', tools: [{ logo: 'figma', label: 'Figma' }, { label: 'Mobbin' }, { logo: 'claude', label: 'Claude Code' }],
        icons: { glance: 'health', targets: 'target', demo: 'play', compromises: 'alert', next: 'test' } }}
      glance={{ summary: 'The project, filled in like an intake slip.', bento: (
        <ResultsV08 p={P} rows={[
          { icon: 'layers', label: 'Screens', note: 'Referrals, fax check, booking, patients, schedule, faxes, insights', value: '7' },
          { icon: 'search', label: 'Fields a person checks', note: 'Only the ones Copilot is unsure of', value: '2', small: 'of 14', ticks: [2, 14] },
          { icon: 'mobile', label: 'Apps the patient needs', note: 'Booking opens from a text link', value: '0' },
          { icon: 'eye', label: 'Contrast', note: 'On every text colour, checked in the eye test', value: 'AA' },
        ]} />
      ) }}
      chapters={chapters}
      sections={sections}
      outcome={{
        lead: 'A referral goes from fax to booked visit without retyping and without a phone call, and a person still checks every field that matters.',
        targets: (
          <ResultsV05 p={P} pill="Target" cards={[
            { icon: 'fax', label: 'Fax to link sent', value: '2', unit: 'min', viz: R05.path('fax', 'phone', '2 min') },
            { icon: 'calendar', label: 'Book from the link', value: '70', unit: '% of patients', viz: R05.gauge(70) },
            { icon: 'shield', label: 'Denied for a misread ID', value: '0', unit: 'claims', viz: R05.ring('shield') },
            { icon: 'phone', label: 'Calls to book', value: '−50', unit: '% per referral', viz: R05.bars(0.5, 'Today', 'Target', '−50%') },
          ]} />
        ),
        demo: 'The prototype runs the whole morning: open Daniel’s referral, settle the two unsure digits, send the link, book as Daniel on the phone, and watch the referral close. Patients, Schedule, Faxes and Insights are clickable too, and a guided tour walks through all of it.',
        compromises: 'Three limits to keep in mind when reading this case study.',
        figures: {
          demo: (
            <TimelineV05 p={P} cta={{ href: PROTOTYPE, text: 'Open the prototype' }}
              facts={[{ icon: 'window', label: 'Also clickable', value: 'Patients, Schedule, Faxes, Insights' }, { icon: 'route', label: 'Guided tour', value: 'Walks through all of it' }]}
              steps={[
                { icon: 'inbox', image: img('design-inbox', MORNING[0].alt), title: 'Open Daniel’s referral', text: 'He sits in Needs your review, with two fields flagged.' },
                { icon: 'search', image: img('shot-source', MORNING[1].alt), title: 'Settle the two unsure digits', text: 'Hover a field to see where it came from on the fax.' },
                { icon: 'send', image: img('shot-ready', MORNING[2].alt), title: 'Send the booking link', text: 'It unlocks once all 14 fields are checked.' },
                { icon: 'mobile', image: img('shot-phone', MORNING[3].alt), title: 'Book as Daniel on the phone', text: 'Pick a day and a time from the text message.' },
                { icon: 'check', image: img('shot-closed', MORNING[4].alt), title: 'Watch the referral close', text: 'Daniel moves to Booked and the log shows each step.' },
              ]} />
          ),
          next: (
            <LimitsV03 p={P}
              side={{ win: 'Clinic Copilot · Insights', image: img('shot-insights', 'Insights: a weekly recap, then referrals, bookings and Copilot accuracy in three columns, labelled sample data'), note: 'The numbers are sample data and labelled so on screen.' }}
              tabs={[
                { label: 'Limits · 3', rows: [
                  { icon: 'fax', title: 'Client kept private', text: 'The clinic, its faxes and its patients stay under NDA, so the data here is realistic but invented.', pill: { icon: 'edit', text: 'NDA' } },
                  { icon: 'user', title: 'One referral, deep', text: 'The story follows Daniel all the way. The other screens use demo patients, and Insights shows sample data.', pill: { icon: 'docs', text: 'Sample data' } },
                  { icon: 'target', title: 'Designed confidence', text: 'The confidence scores are designed, not produced by a real model.', pill: { icon: 'palette', text: 'Designed' } },
                ] },
                { label: 'Next · 3', rows: [
                  { icon: 'clock', title: 'A morning at the desk', text: 'Sit with three front-desk coordinators for a morning to count where time really goes.', pill: { icon: 'flag', text: '1 · First', ac: true } },
                  { icon: 'search', title: 'Planted errors', text: 'Test the fax check with planted errors to see whether people catch them.', pill: { icon: 'flag', text: '2 · Second' } },
                  { icon: 'mobile', title: 'Patients over 65', text: 'Test the booking link with patients over 65 on their own phones.', pill: { icon: 'flag', text: '3 · Third' } },
                ] },
              ]} />
          ),
        },
        next: 'Three checks, in order, for the next round with the clinic.',
      }}
    />
  )
}
