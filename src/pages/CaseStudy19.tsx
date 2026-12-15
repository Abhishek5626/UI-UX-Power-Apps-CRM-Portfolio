import type { CSSProperties } from 'react'
import { ConceptStudy, type Section } from './ConceptStudy.tsx'
import type { CaseData } from '../components/case-kit/types.ts'
import { EyeChart, FaxIn, IntakeSlip, LabReport, MiniDesk, TreatmentOptions, Vitals, type Moment, type Option, type Visit } from '../components/clinic-kit/ClinicKit.tsx'
import { DemoPath, Morning, NoteCards, Parts, PickSheets, Rounds } from '../components/clinic-kit/Story.tsx'
import json from './case-data/clinic-copilot.json'

/** Clinic Copilot: a labelled concept, told as one referral's morning, 8:42 to 9:05. Its figures are clinic objects
 *  (clinic-kit), so it shares no figure types with the other case studies. Source: portfolio-outreach/p2-prototype. */
const data = json as CaseData
const PROTOTYPE = 'https://cliniccopilot.vercel.app'
const BASE = '/case-study-19'
const SCREEN = '2000 / 1250'

const DIRECTIONS: Option[] = [
  { name: 'File it automatically', idea: 'Copilot writes every field straight into the patient record; staff fix mistakes later.', good: 'No clicks at all for the front desk.', bad: 'A misread insurance ID turns into a denied claim weeks later.' },
  { name: 'Book by text chat', idea: 'A bot texts the patient and books the visit through a conversation.', good: 'Feels personal, and needs no screen at the clinic.', bad: 'Slow back-and-forth, and easy to misunderstand a date.' },
  { name: 'Check, then link', idea: 'Staff settle only the fields Copilot is unsure of, then the patient books from a link.', good: 'A person checks 2 of 14 fields, and the patient picks their own time.', bad: 'Needs a confidence score per field, and a booking page with no login.', chosen: true },
]

// Only rounds that really happened, with the feedback word for word.
const VISITS: Visit[] = [
  { title: 'First build', showed: 'The three screens, built on the same shell as Agent Control Room: left sidebar, Inter, rounded pills, warm grey.',
    feedback: "I see almost everything looks the same, I don't want that. All the projects should look totally different.",
    changed: 'Gave the clinic its own world, coded straight in the prototype: serif headings on cream paper, navy ink, marigold for anything that needs a check, square corners and a board.',
    after: <img src={`${BASE}/round-paper.webp`} alt="The paper version of the inbox: navy top bar, serif headings, three columns on cream" loading="lazy" /> },
  { title: 'Paper world', showed: 'The paper version, designed directly in code.',
    feedback: 'It still looks very AI generated. I really like the rounded cards in Bevel, and the elements in Plain and Warby Parker. Let\'s design in Figma first and follow that.',
    changed: 'Went back to Figma first. Soft white cards floating on grey with large corners and rings from Bevel, calm grouped rows from Plain, rounded day and time chips from Warby Parker.',
    after: <img src={`${BASE}/round-figma-v2.webp`} alt="Figma version 2 of the inbox: white rounded cards on grey, grouped rows and three progress rings" loading="lazy" /> },
  { title: 'Figma v2', showed: 'The three screens in Figma, in the soft rounded style.',
    feedback: 'Looks much better than before, but I want the aesthetics of Airwallex. See how clean the text looks.',
    changed: 'Kept the layout and made the text calm: every weight one step lighter, every size one step smaller, plain labels above slim 40 px fields.',
    after: <img src={`${BASE}/round-figma-v3.webp`} alt="Figma version 3 of the inbox: the same layout with lighter, smaller text" loading="lazy" /> },
  { title: 'Figma v3', showed: 'The cleaner version, still close to the other projects in font, icons and button colour.',
    feedback: 'Use a different font combination, a different free icon pack, and different primary and secondary button colours so this project looks different.',
    changed: 'Plus Jakarta Sans for titles with DM Sans for text, Phosphor icons instead of Lucide, deep teal primary buttons and pale teal secondary buttons. Then the prototype was rebuilt to match.',
    after: <img src={`${BASE}/design-inbox.webp`} alt="The final inbox: teal buttons, Phosphor icons, Plus Jakarta Sans titles" loading="lazy" /> },
  { title: 'Four more screens', showed: 'Patients, Schedule, Faxes and Insights in Figma, in the same style as the main flow.',
    feedback: 'These screens look too stale and normal. Search more nicer aesthetic screens in Mobbin, first show me the inspirations.',
    changed: 'Searched Mobbin again and laid 24 new references out on a numbered board in Figma, six per screen, each captioned with what to take from it. The pick was then made from the board.',
    before: <img src={`${BASE}/round-patients-v2.webp`} alt="The earlier Patients screen: a plain table of patients" loading="lazy" />,
    after: <img src={`${BASE}/round-inspo-patients.webp`} alt="The numbered inspiration board for Patients: six captioned references" loading="lazy" /> },
  { title: 'Picks from the board', showed: 'The board of 24 numbered references.',
    feedback: 'When clicked on the list items it opens the sliding drawer with the details of the patient. For Schedule I really like the big image of users, which could be the patients. For fax I really like how the bg is in the fax container, here the fax and the other side will obtain 50% 50% screen.',
    changed: 'Patients became cards from Workable and Time2book with a progress line for sessions. Schedule got today\u2019s patients as big faces over the week grid, from Fresha and Workable. Faxes split the screen in half with the fax on a tinted ground, from Mercury. Insights took its columns from Mercury and Monarch.',
    before: <img src={`${BASE}/round-drawer-v1.webp`} alt="The first patient drawer: a smaller card with a stats row and file thumbnails" loading="lazy" />,
    after: <img src={`${BASE}/shot-schedule.webp`} alt="The new Schedule: today's patients as big faces above the week grid" loading="lazy" /> },
  { title: 'Patient panel', showed: 'The new screens in Figma, with a first patient drawer.',
    feedback: 'Can you also create a sliding panel which appears when clicked on any list items. It will have more details and also the report. Apart from this all the new screens look very nice.',
    changed: 'Designed a fuller panel: nine details in a grid, the Copilot summary, and the referral fax itself shown large as the report, with tabs for the full report, visits and files. Then all five screens were coded into the prototype.',
    after: <img src={`${BASE}/shot-panel.webp`} alt="The patient panel slid in over the patient list, with details, summary and the referral fax" loading="lazy" /> },
  { title: 'Calmer banner', showed: 'The coded Patients screen with a dark teal banner about new patients.',
    feedback: 'Can you make the container light pastel colour, right now it is taking too much attention.',
    changed: 'The banner became a soft mint-to-cream fade with dark text, so only its Review button stands out, not the whole strip.',
    after: <img src={`${BASE}/shot-patients.webp`} alt="The Patients screen with a light pastel banner above the patient cards" loading="lazy" /> },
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
  { name: 'Overview', detail: 'One referral, one morning', id: 'cc-overview' },
  { name: '8:42 · A fax arrives', detail: 'Who this is for, and the problem', id: 'cc-fax' },
  { name: '8:43 · Choosing the treatment', detail: 'References and three directions', id: 'cc-choose' },
  { name: '8:50 · Every part has a reason', detail: 'Pins on the real screens', id: 'cc-parts' },
  { name: '9:05 · Booked', detail: 'Five moments, 8:42 to 9:05', id: 'cc-morning' },
  { name: 'The rest of the day', detail: 'Patients, schedule, faxes, insights', id: 'cc-day' },
  { name: 'The patient’s chart', detail: 'Eight rounds of feedback', id: 'cc-chart' },
  { name: 'An eye test', detail: 'Readable at eighty', id: 'cc-eye' },
  { name: 'Lab report', detail: 'Tokens and working parts', id: 'cc-lab' },
  { name: 'Outcome', detail: 'Targets for a pilot', id: 'cc-outcome' },
]

const shot = (name: string, alt: string) => <img className="cs-media ac-shot" src={`${BASE}/${name}.webp`} width={2000} height={1250} alt={alt} loading="lazy" />

const sections: Section[] = [
  {
    id: 'cc-fax',
    label: '8:42',
    title: 'A fax arrives at Northside Physio.',
    lead: 'Dr. Ana Liu faxes a referral for Daniel’s knee. Normally someone retypes it, then phones Daniel until he picks up. Every step is manual, and every step can go wrong.',
    blocks: [
      { title: 'Maya, at the front desk', text: 'Maya is the intake coordinator. She handles 20 to 30 referrals a day between phone calls and walk-ins. Faxes are blurry, handwriting is worse, and one wrong digit in an insurance ID means a denied claim weeks later.', ratios: [] },
      { title: 'Daniel, at home', text: 'Daniel was told “they will call you” and does not know who “they” are. Calling patients takes several tries, and a referral that is never booked is care that never happens.', ratios: [] },
      { title: 'The rules of the room', text: 'Staff stay in control of anything that goes into a medical record. Patients range from teenagers to people in their eighties, many on old phones, so booking cannot need an app, an account or small tap targets. Everything meets WCAG AA.', ratios: [SCREEN], figure: shot('shot-source', 'The fax check: the faxed page beside the form, one field outlined where it came from') },
    ],
  },
  {
    id: 'cc-choose',
    label: '8:43',
    title: 'Choosing the treatment',
    lead: 'Before designing, I looked at how other products handle documents, inboxes and bookings, picked what to keep from numbered sheets, and weighed three directions.',
    blocks: [
      { title: 'The pick sheets', text: 'For the four supporting screens I laid six Mobbin references per screen on numbered sheets and picked from them. The picked ones are marked, with the reason for each. The rest stayed on the sheet.', ratios: ['auto'], figure: <PickSheets base={BASE} picks={PICKS} /> },
      { title: 'What the research said', text: 'Document tools trust the AI completely or not at all. The useful middle is to trust it field by field: show how sure it is, and ask a person only about the few fields it is not sure of. The best booking apps answer “who, where, covered?” before “when?”.', ratios: [] },
      { title: 'Three treatment options', text: 'Filing everything automatically was fastest but put wrong IDs into records. Booking by text chat felt personal but was slow and easy to misread. Checking only the unsure fields, then sending a booking link, kept a person in control and let the patient choose.', ratios: ['auto'], figure: <TreatmentOptions items={DIRECTIONS} /> },
    ],
  },
  {
    id: 'cc-parts',
    label: '8:50',
    title: 'Every part has a reason',
    lead: 'Each numbered pin marks a part of the real screen. Click one to see the reference it came from and why it is there.',
    blocks: [
      { title: 'The three screens of the story', text: 'The inbox where Maya starts, the fax check where she settles two digits, and the booking page Daniel opens on his phone.', ratios: ['auto'], figure: <Parts screens={data.screens} refs={data.refs} base={BASE} /> },
    ],
  },
  {
    id: 'cc-morning',
    label: '9:05',
    title: 'From fax to booked in 23 minutes',
    lead: 'Pick a time to follow Daniel’s referral through the morning in the prototype.',
    blocks: [
      { title: 'Daniel’s morning', text: 'Five moments, each a real screen from the prototype. The only person who types anything is Daniel, choosing his own time.', ratios: ['auto'], figure: <Morning moments={MORNING} base={BASE} /> },
    ],
  },
  {
    id: 'cc-day',
    label: 'After 9:05',
    title: 'The rest of Maya’s day',
    lead: 'A referral is one moment in a patient’s care. Four more screens cover the rest of the front desk, each designed from the circled picks on the sheets.',
    blocks: [
      { title: 'Patients, and their record', text: 'Each patient is a card with who referred them, their insurance, the next visit and a thin line for how far through their sessions they are. Clicking a card slides in their record: details, Copilot’s summary and the referral fax itself.', ratios: [SCREEN], figure: shot('shot-panel', 'The patient panel over the list: nine details, the Copilot summary and the referral fax as the report') },
      { title: 'Schedule, face first', text: 'The day opens with the people coming in, in order, with a ring on whoever is in the room now. Below, the week shows each therapist’s visits. Clicking a visit shows who it is and lets Maya check them in.', ratios: [SCREEN], figure: shot('shot-schedule', 'The schedule: today’s patients as big faces, the week grid, and a visit card open for Daniel at 9:10') },
      { title: 'Faxes, half and half', text: 'The fax takes half the screen on a tinted ground, and what Copilot read takes the other half, with unsure fields in amber. Settling them on the check screen turns them green here too.', ratios: [SCREEN], figure: shot('shot-faxes', 'The fax screen: what Copilot read on the left, the faxed pages on a tinted ground on the right') },
      { title: 'Insights, as sample data', text: 'Three columns answer three questions: how many referrals came in, how many got booked and why the rest stall, and how often Copilot read a field right. The numbers are sample data and labelled so on screen.', ratios: [SCREEN], figure: shot('shot-insights', 'Insights: a weekly recap, then referrals, bookings and Copilot accuracy in three columns, labelled sample data') },
    ],
  },
  {
    id: 'cc-chart',
    label: 'The chart',
    title: 'Eight visits, eight notes',
    lead: 'Every review round, written up like a progress note: what I heard, word for word, what I had shown, and the plan that followed.',
    blocks: [
      { title: 'Progress notes', text: 'The first build looked like another project, the code-first redesign looked generated, two Figma rounds gave the clinic its own fonts, icons and colours, and four more shaped the rest of the front desk.', ratios: ['auto'], figure: <Rounds visits={VISITS} /> },
    ],
  },
  {
    id: 'cc-eye',
    label: 'Eye test',
    title: 'Readable on a fax, usable at eighty',
    lead: 'Clinics serve everyone, so accessibility is the baseline. Every text colour is read here like an eye chart, on the surface it really sits on.',
    blocks: [
      { title: 'The chart', text: 'Every text colour passes WCAG AA on its surface. White on the teal button is 6.1:1. The pale teal used for dots and lines fails as text, so it is never used for text.', ratios: ['auto'], figure: <EyeChart tokens={data.tokens} /> },
      { title: 'Big, calm targets, never colour alone', text: 'On the phone, days are 84 px tall and time slots 56 px, well above the 44 px minimum, and the Book button repeats the chosen time. Every status is a word next to an icon, a full day says Full, and a taken time is struck through, not just greyed out.', ratios: [] },
    ],
  },
  {
    id: 'cc-lab',
    label: 'Lab report',
    title: 'The design system, tested',
    lead: 'The tokens come back like lab results: each colour, size and radius against the range it has to stay in. The prototype reads the same tokens from one file.',
    blocks: [
      { title: 'Results', text: 'Plus Jakarta Sans for titles, DM Sans for text and Phosphor icons, so the clinic shares nothing with my other projects. Click a colour result to copy it.', ratios: ['auto'], figure: <LabReport tokens={data.tokens} /> },
      { title: 'A small front desk that works', text: 'The parts of the product, wired together instead of laid out on a sheet: filters, a referral row, the two field checks and the send button that stays locked until both are settled. Try it.', ratios: ['auto'], figure: <MiniDesk /> },
    ],
  },
]

export function CaseStudy19() {
  return (
    <ConceptStudy
      title="Clinic Copilot"
      summary="AI intake for clinics. Copilot reads faxed referrals, a person checks only what it is unsure of, and the patient books from a text link, with no app and no phone tag."
      meta={['Product design concept', '2026, healthcare']}
      prototype={PROTOTYPE}
      theme={{ '--q-metric': '#E3F1EE' } as CSSProperties}
      hero={<FaxIn />}
      role="Solo product designer on a self-initiated concept: research, flows, UI, accessibility, the design tokens and the coded prototype. Tools: Mobbin, Figma, Claude Code and a capture script that measures the prototype for this case study."
      glance={{ summary: 'The concept, filled in like an intake slip.', bento: (
        <IntakeSlip rows={[
          ['Screens', '7', 'Referrals, fax check, booking, patients, schedule, faxes, insights'],
          ['Fields a person checks', '2 of 14', 'Only the ones Copilot is unsure of'],
          ['Apps the patient needs', '0', 'Booking opens from a text link'],
          ['Contrast', 'AA', 'On every text colour, checked in the eye test'],
        ]} />
      ) }}
      chapters={chapters}
      sections={sections}
      outcome={{
        lead: 'A referral goes from fax to booked visit without retyping and without a phone call, and a person still checks every field that matters.',
        targets: (
          <Vitals items={[
            { k: 'Fax to link sent', v: '2 min', unit: 'target', tone: 'teal' },
            { k: 'Book from the link', v: '70%', unit: 'of patients · target', tone: 'green' },
            { k: 'Denied for a misread ID', v: '0', unit: 'claims · target', tone: 'amber' },
            { k: 'Calls to book', v: '−50%', unit: 'per referral · target', tone: 'blue' },
          ]} />
        ),
        demo: 'The prototype runs the whole morning: open Daniel’s referral, settle the two unsure digits, send the link, book as Daniel on the phone, and watch the referral close. Patients, Schedule, Faxes and Insights are clickable too, and a guided tour walks through all of it.',
        compromises: 'Three limits to keep in mind when reading this case study.',
        figures: {
          demo: <DemoPath base={BASE} href={PROTOTYPE} more={['Patients', 'Schedule', 'Faxes', 'Insights', 'Guided tour']} steps={[
            { img: 'design-inbox', alt: MORNING[0].alt, title: 'Open Daniel’s referral', text: 'He sits in Needs your review, with two fields flagged.' },
            { img: 'shot-source', alt: MORNING[1].alt, title: 'Settle the two unsure digits', text: 'Hover a field to see where it came from on the fax.' },
            { img: 'shot-ready', alt: MORNING[2].alt, title: 'Send the booking link', text: 'It unlocks once all 14 fields are checked.' },
            { img: 'shot-phone', alt: MORNING[3].alt, title: 'Book as Daniel on the phone', text: 'Pick a day and a time from the text message.' },
            { img: 'shot-closed', alt: MORNING[4].alt, title: 'Watch the referral close', text: 'Daniel moves to Booked and the log shows each step.' },
          ]} />,
          compromises: <NoteCards kicker="Limit" items={[
            ['No real clinic', 'No real clinics, faxes or patients, so the data is realistic but invented.'],
            ['One referral, deep', 'The story follows Daniel all the way. The other screens use demo patients, and Insights shows sample data.'],
            ['Designed confidence', 'The confidence scores are designed, not produced by a real model.'],
          ]} />,
          next: <NoteCards kicker="Test" items={[
            ['A morning at the desk', 'Sit with three front-desk coordinators for a morning to count where time really goes.'],
            ['Planted errors', 'Test the fax check with planted errors to see whether people catch them.'],
            ['Patients over 65', 'Test the booking link with patients over 65 on their own phones.'],
          ]} />,
        },
        next: 'Three tests, in order, before the concept goes near a real clinic.',
      }}
    />
  )
}
