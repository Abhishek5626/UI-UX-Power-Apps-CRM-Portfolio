/*
 * Variant map (CS25 brief, outline approved by the user 28 Dec). Told from the broker's day: portal hopping first.
 *   Portal hopping          · At a glance                  -> problem-06     ProblemV06
 *                           · The site today               -> problem-02     ProblemV02
 *   Who opens this page     · A brokerage principal        -> profile-12     ProfileV12
 *   What the page has to do · Four jobs                    -> problem-14     ProblemV14
 *   Borrowed, piece by piece· Section by section           -> inspiration-03 InspirationV03 (thumbnails are crops of the final parts)
 *   The call we made        · Draw the product, or not     -> compared-09    ComparedV09
 *                           · Early access over prices     -> limits-08      LimitsV08
 *   The page, on every screen · Desktop                    -> decisions-04   DecisionsV04
 *                           · Phone                        -> screens-03     ScreensV03
 *                           · Try it                       -> the prototype button alone
 *                           · Not proven yet               -> limits-06      LimitsV06
 * Every final-site image is shot by saas-taste/tools/case_shots.js from saas-taste/databraid/site/case_shots.json; never crop them by hand.
 */
import type { CSSProperties } from 'react'
import { ConceptStudy, type Section } from './ConceptStudy.tsx'
import { ProblemV02, ProblemV06, ProblemV14 } from '../components/variants/Problem.tsx'
import { ProfileV12 } from '../components/variants/Profile.tsx'
import { InspirationV03 } from '../components/variants/Inspiration.tsx'
import { ComparedV09 } from '../components/variants/Compared.tsx'
import { LimitsV06, LimitsV08 } from '../components/variants/Limits.tsx'
import { DecisionsV04 } from '../components/variants/Decisions.tsx'
import { ScreensV03 } from '../components/variants/Screens.tsx'
import { Ico, Vx } from '../components/variants/parts.tsx'
import './case-study-25.css'

/** DataBraid: an unsolicited redesign proposal for databraid.ai, not commissioned. All site copy is DataBraid's own words
 *  (saas-taste/databraid/COPY.md); product screens are drawn from those words, not from DataBraid's real product. */
const BASE = '/case-study-25'
const P = 'databraid'
const AUTO = ['auto']
const PROTOTYPE = 'https://databraid-redesign-proposal.vercel.app/'

const ALT: Record<string, string> = {
  'old-desktop': 'databraid.ai today: “One Workspace. Any Carrier.” beside one diagram of carrier portals, BMS and client data, then a dark band and the start of How DataBraid Works',
  'old-phone': 'databraid.ai on a phone: the wordmark, the headline, a paragraph and a Book a Demo button',
  'hero-desktop': 'The proposed hero: “One Workspace. Any Carrier.” with Book a Demo, and a DataBraid Workspace window showing a policy change waiting for broker review',
  'hero-phone': 'The proposed hero on a phone: CSIO eDocs Certified, the headline, two buttons and the workspace window',
  'hero-phone-top': 'The proposed hero on a phone: CSIO eDocs Certified, “One Workspace. Any Carrier.”, the paragraph and two buttons',
  'services-desktop': 'The proposed ecosystem section: “Built for the insurance ecosystem that already exists.” over a diagram from your brokers, through DataBraid Workspace, to carrier systems',
  'services-phone': 'The ecosystem section on a phone: the heading and the diagram stacked',
  'how-desktop': 'The proposed How DataBraid Works: a Book a Demo button, a stack of policy cards with Approve and Edit, and four steps below',
  'how-phone': 'How DataBraid Works on a phone: the heading, the policy cards and the four steps in a column',
  'proof-desktop': 'The proposed proof section: “Built with brokerages like you” and three dark cards, each with a small workspace picture and a quote with a blank name line',
  'proof-phone': 'The proof section on a phone: the label, the heading and the first quote card',
  'pricing-desktop': 'The proposed early-access section: “Help shape what comes next”, a Design Partner card marked Now open with Early access, and two Talk to us cards',
  'pricing-phone': 'The early-access section on a phone: the Design Partner card first, then the two Talk to us cards',
  'book-desktop': 'The proposed closing band: “Become a DataBraid Design Partner” with an email field and Start the conversation, over a redrawn braid diagram',
  'book-phone': 'The closing band on a phone: the heading, the email field and the diagram',
  'footer-desktop': 'The proposed footer: Company and Brokers links, the Toronto and Kitchener addresses, and a large DataBraid wordmark',
}
const PART: Record<string, string> = {
  'part-nav': 'The nav bar: the DataBraid wordmark, four links and a Book a Demo button',
  'part-hero-strip': 'A small outlined pill: CSIO eDocs Certified',
  'part-hero-heading': 'The headline “One Workspace. Any Carrier.”, the second line in red',
  'part-hero-body': 'The hero paragraph in plain dark text',
  'part-hero-buttons': 'Two pill buttons: a red Book a Demo and an outlined Become a Design Partner',
  'part-hero-visual': 'The DataBraid Workspace window on a soft lavender field',
  'part-services-heading': 'The heading “Built for the insurance ecosystem that already exists.”',
  'part-services-intro': 'One line: “A broker-centric workspace built around how brokers actually work across carriers.”',
  'part-services-diagram': 'The diagram: Quoting, Policy changes and Servicing on the left, DataBraid Workspace in the middle, carrier systems on the right',
  'part-how-heading': 'The heading “How DataBraid Works”',
  'part-how-intro': 'The intro paragraph about carrier APIs and agents under broker control',
  'part-how-button': 'A red Book a Demo pill button',
  'part-how-steps': 'Four steps in a row, each with a small icon, a title and a line',
  'part-how-picture': 'A stack of policy cards with status chips, and a change waiting with Approve and Edit',
  'part-proof-label': 'A dark pill: Trusted by Top Brokerages',
  'part-proof-heading': 'The heading “Built with brokerages like you”',
  'part-proof-intro': 'One line: “DataBraid creates a more consistent way for brokers to work across carriers.”',
  'proof-desktop': 'The whole proof section on its warm band: a dark label, the heading and three quote cards',
  'pricing-desktop': 'Three plan cards: Design Partner marked Now open with Early access, and two Talk to us cards',
  'book-desktop': 'A rounded cream band: “Become a DataBraid Design Partner”, an email field and a red button, over a braid diagram',
  'footer-desktop': 'A dark footer with two link columns, two addresses and a giant DataBraid wordmark',
  'part-proof-quotes': 'Three dark cards with small workspace pictures, each above a quote and a blank name line',
}
const img = (name: string) => ({ src: `${BASE}/${name}.webp`, alt: ALT[name] })
const ref = (part: string, app: string, take: string, gave: string) => ({ src: `${BASE}/${part}.webp`, alt: PART[part], app, take, part: gave })

const ROLE = 'Solo designer. An unsolicited redesign of databraid.ai; DataBraid did not ask for it and has not reviewed it. Every line of copy is DataBraid’s own. The product screens are drawn from their words, not taken from their real product.'

const chapters = [
  { name: 'Portal hopping', detail: 'The broker’s problem, and the site’s', id: 'db-hopping' },
  { name: 'Who opens this page', detail: 'A brokerage principal', id: 'db-who' },
  { name: 'What the page has to do', detail: 'Four jobs, in order', id: 'db-jobs' },
  { name: 'Borrowed, piece by piece', detail: 'What each reference gave', id: 'db-borrowed' },
  { name: 'The call we made', detail: 'Draw the product, or keep a diagram', id: 'db-call' },
  { name: 'The page, on every screen', detail: 'Desktop, phone, and what is unproven', id: 'db-page' },
]

const sections: Section[] = [
  {
    id: 'db-who',
    label: 'Who opens this page',
    title: 'Someone who runs a brokerage',
    lead: 'DataBraid sells to brokerages, so the reader is a principal, or the lead of an operations or servicing team. The rest is my reading, not research.',
    blocks: [
      { title: 'The reader', icon: 'user', text: 'Plain and practical. They know every portal by heart and have heard plenty of AI promises.', ratios: AUTO, figure: (
        <ProfileV12 p={P} icon="user" title="A brokerage principal or servicing lead"
          body="Their team logs in to one carrier portal after another and types the same client details again. They want to see how the work would change, in plain words, before they book a demo."
          image={img('old-phone')} footLabel="Who it is for" footPill={{ icon: 'info', text: 'My reading' }}
          needsTitle="What they look for first" needsLabel="Ticked: what databraid.ai answers today" needs={[
            { icon: 'doc', text: 'What it does, in plain words', picked: true },
            { icon: 'window', text: 'What the workspace looks like' },
            { icon: 'layers', text: 'Whether it fits their BMS', picked: true },
            { icon: 'shield', text: 'Who stands behind it', picked: true },
            { icon: 'users', text: 'How to get in early' },
          ]} />
      ) },
      { title: 'How the page talks to them', icon: 'chat', text: 'Short sentences, no AI buzz, the broker always in control. That is how DataBraid already writes: “Brokers apply their expertise, make the decisions and remain accountable for the client relationship.” The redesign keeps their voice and changes what the page shows.', ratios: [] },
    ],
  },
  {
    id: 'db-jobs',
    label: 'What the page has to do',
    title: 'Show it, prove it, then invite them in',
    lead: 'Four jobs, in the order a visitor meets them. Two can be done with DataBraid’s real content today; two still need DataBraid.',
    blocks: [
      { title: 'Four jobs', icon: 'checklist', text: 'Ticked jobs use only real content. The others are drawn or labelled placeholders until DataBraid fills them.', ratios: AUTO, figure: (
        <ProblemV14 p={P} builtLabel="Real content" plannedLabel="Needs DataBraid" steps={[
          { icon: 'alert', title: 'Show the problem', built: true,
            text: 'Name portal hopping in their words: “Carrier portals. Different credentials. Duplicate data entry. Different workflows.”' },
          { icon: 'window', title: 'Show the answer as screens', built: false,
            text: 'One workspace on screen: a client, their policies per carrier, and a change waiting for broker review. Drawn from their words for now.' },
          { icon: 'shield', title: 'Earn trust', built: false,
            text: 'CSIO eDocs certification and three real broker quotes. The quotes have no names yet, so the name lines are marked placeholders.' },
          { icon: 'users', title: 'Sign up Design Partners', built: true,
            text: 'Their real programme: early access to DataBraid Workspace and working directly with the team. One email field to start.' },
        ]} />
      ) },
    ],
  },
  {
    id: 'db-borrowed',
    label: 'Borrowed, piece by piece',
    title: 'Each part from the site that does it best',
    lead: 'I studied real SaaS sites section by section and took one part from each: a layout, a heading style, a button. I took the structure, never their art, words or logos. The look of the whole page is Thatch’s.',
    blocks: [
      { title: 'Section by section', icon: 'layers', text: 'Pick a section. On the left, the final section on a phone; on the right, each part and the site it came from. Every picture here is a crop of the DataBraid page, not the reference.', ratios: AUTO, figure: (
        <InspirationV03 p={P} title="Where each part came from" small="Crops of the final page, credited to the site that gave the idea." source="Real SaaS sites" product="" screens={[
          { key: 'hero', label: 'Hero', icon: 'home', image: img('hero-phone'), refs: [
            ref('part-hero-visual', 'Human Interest', 'Took: the split hero, the headline style and a big product picture on a soft field. Left: their photos and illustrations.', 'Heading and picture'),
            ref('part-nav', 'Rulebase', 'Took: a light, spaced-out nav with one button on the right. Left: their links and logo.', 'Nav'),
            ref('part-hero-strip', 'Upflow', 'Took: a small pill above the headline. Here it carries a real fact, CSIO eDocs Certified. Left: their announcement.', 'Top pill'),
            ref('part-hero-body', 'Thatch', 'Took: the body type, and the look of the whole page: warm cream, red pill buttons, rounded cards. Left: their 3D art.', 'Body and look'),
            ref('part-hero-buttons', 'Highnote', 'Took: two pill buttons side by side, main and outlined. Left: their black button; ours is red.', 'Buttons'),
          ] },
          { key: 'services', label: 'Ecosystem', icon: 'layers', image: img('services-phone'), refs: [
            ref('part-services-heading', 'Thatch', 'Took: the cream band and the large two-line heading. Left: their words.', 'Background and heading'),
            ref('part-services-intro', 'Highnote', 'Took: one quiet line under the heading. Left: their developer copy.', 'Intro'),
            ref('part-services-diagram', 'Forest', 'Took: a wide diagram of what connects to what, inputs on one side and outputs on the other. Left: their product.', 'Diagram'),
          ] },
          { key: 'how', label: 'How it works', icon: 'route', image: img('how-phone'), refs: [
            ref('part-how-heading', 'Thatch', 'Took: the plain section heading. Left: their wording.', 'Heading'),
            ref('part-how-intro', 'Highnote', 'Took: the split layout and the bone background behind the intro. Left: their code samples.', 'Background and intro'),
            ref('part-how-button', 'Enterpret', 'Took: one button under the intro instead of a link list.', 'Button'),
            ref('part-how-picture', 'Dub', 'Took: a big picture beside the copy and a row of steps under it. Left: their product UI.', 'Steps and picture'),
          ] },
          { key: 'proof', label: 'Proof', icon: 'shield', image: img('proof-phone'), refs: [
            ref('part-proof-quotes', 'Dovetail', 'Took: quote cards with a picture above each quote. Left: their names and photos; ours stay blank.', 'Quote cards'),
            ref('part-proof-heading', 'Steadily', 'Took: one centred heading over the proof.', 'Heading'),
            ref('part-proof-label', 'Forest', 'Took: a small dark label above the heading.', 'Label'),
            ref('part-proof-intro', 'Hex', 'Took: a single short line under the heading.', 'Intro'),
            ref('proof-desktop', 'Column', 'Took: the warm background band behind the whole section.', 'Background'),
          ] },
          { key: 'end', label: 'Early access and footer', icon: 'users', image: img('pricing-phone'), refs: [
            ref('pricing-desktop', 'Surfe', 'Took: three plan cards with the first one lifted. Left: their prices; DataBraid has none.', 'Early access'),
            ref('book-desktop', 'Steadily', 'Took: one rounded band with a heading and one field. Left: their art; the braid diagram is redrawn.', 'Closing band'),
            ref('footer-desktop', 'Pleo', 'Took: a dark footer with a giant wordmark. Left: their columns; ours use only real links.', 'Footer'),
          ] },
        ]} />
      ) },
    ],
  },
  {
    id: 'db-call',
    label: 'The call we made',
    title: 'Show the workspace, even before it is real',
    lead: 'DataBraid publishes no product screens. The whole point of the redesign is to show, not tell. That left one real trade-off, and a smaller one about the offer.',
    blocks: [
      { title: 'Drawn screens, or a diagram', icon: 'sliders', text: 'I chose A. Each drawn screen can be swapped for a real one once DataBraid shares it.', ratios: AUTO, figure: (
        <ComparedV09 p={P} chosenLabel="Chosen" items={[
          { name: 'A. Draw the screens now', icon: 'edit', chosen: true,
            idea: 'Build the workspace in HTML from their words: a client, policies per carrier, a change waiting for broker review. Sample names only.',
            good: 'A broker sees how their day would change.', bad: 'It is my reading of the product. It must be swapped for real screens.',
            sketch: [[6, 10, 40, 10, 'accent'], [6, 26, 30, 6, 'tile'], [6, 44, 88, 48, 'panel'], [10, 50, 36, 36, 'alert'], [50, 50, 40, 16, 'input'], [50, 70, 40, 16, 'input']] },
          { name: 'B. Keep an abstract diagram', icon: 'layers',
            idea: 'Redraw today’s diagram, portals and BMS flowing into DataBraid, and polish the type and layout around it.',
            good: 'Nothing on the page is my guess.', bad: 'The page keeps telling instead of showing, which is the problem this work is for.',
            sketch: [[6, 10, 40, 10, 'accent'], [6, 26, 30, 6, 'tile'], [10, 48, 20, 10, 'tile'], [10, 66, 20, 10, 'tile'], [42, 56, 14, 14, 'alert'], [68, 56, 24, 10, 'tile']] },
        ]} />
      ) },
      { title: 'Early access, not a price table', icon: 'users', text: 'DataBraid has no public prices; the only ways in are Book a Demo and the Design Partner programme. So the plan cards lead with Design Partner, and the other two say Talk to us.', ratios: AUTO, figure: (
        <LimitsV08 p={P}
          left={{ icon: 'money', title: 'A price table', small: 'What most SaaS sites show', rows: [
            { icon: 'alert', title: 'Prices I would invent', text: 'DataBraid publishes none, and a made-up number is a claim.' },
            { icon: 'minus', title: 'Plans that do not exist', text: 'Seats, tiers and trials are nowhere in their words.' },
          ] }}
          right={{ icon: 'users', title: 'Early access first', small: 'Chosen', rows: [
            { icon: 'check', title: 'A real programme', text: '“Get early access to DataBraid Workspace and help influence what we build.”' },
            { icon: 'edit', title: 'Placeholders say so', text: 'The two other cards carry “Plan names and contents are placeholders for DataBraid to set.”' },
          ] }} />
      ) },
    ],
  },
  {
    id: 'db-page',
    label: 'The page, on every screen',
    title: 'The same words, now with the workspace in view',
    lead: 'The final page at 1440 and on a 390-wide phone. It is a proposal: not live, and not reviewed by DataBraid.',
    blocks: [
      { title: 'On a desktop', icon: 'laptop', text: 'Pick a part to see it and why it matters.', ratios: AUTO, figure: (
        <DecisionsV04 p={P} notes={[
          { icon: 'window', title: 'The workspace in the hero', win: 'Hero', image: img('hero-desktop'), from: 'Their words: “One Workspace. Any Carrier.”',
            text: 'The first screen shows a client, two carrier policies and a policy change waiting for broker review. The headline is theirs, word for word.' },
          { icon: 'layers', title: 'It fits what they already use', win: 'Ecosystem', image: img('services-desktop'), from: 'Their words: “Built for the insurance ecosystem that already exists.”',
            text: 'Quoting, policy changes and servicing on one side, carrier portals, carrier APIs, BMS and client data on the other, with the workspace between.' },
          { icon: 'check', title: 'The broker approves', win: 'How it works', image: img('how-desktop'), from: 'Their words: “Keep the broker in control.”',
            text: 'Nothing goes to the carrier until the broker presses Approve. The four steps under it are their own four lines.' },
          { icon: 'quote', title: 'Real quotes, honest blanks', win: 'Proof', image: img('proof-desktop'), from: 'Their three quotes, unchanged; no names exist.',
            text: 'Each quote sits under a small workspace picture. The name line reads [Name], Broker · [Brokerage] until DataBraid adds real names.' },
          { icon: 'users', title: 'Early access as the offer', win: 'Early access', image: img('pricing-desktop'), from: 'Their programme: “Become a DataBraid Design Partner”.',
            text: 'Design Partner leads, marked Now open. The other two cards are placeholders and say so.' },
          { icon: 'mail', title: 'One field to start', win: 'Closing band', image: img('book-desktop'), from: 'Their button: “Start the conversation”.',
            text: 'The page ends on a single ask, an email field, over the braid diagram redrawn in the page’s colours.' },
        ]} />
      ) },
      { title: 'On a phone', icon: 'mobile', text: 'Each section stacks in reading order, heading first. Scroll inside the phone to see a whole section.', ratios: AUTO, figure: (
        <ScreensV03 p={P} icon="mobile" title="390 wide" small="The same sections, one column." shots={[
          { label: 'Hero', icon: 'home', image: img('hero-phone'), title: 'The workspace on the first screen', text: 'Headline, two buttons, then the workspace window, all before the first scroll ends.' },
          { label: 'Ecosystem', icon: 'layers', image: img('services-phone'), title: 'The diagram, stacked', text: 'Brokers on top, the workspace in the middle, carrier systems below.' },
          { label: 'How', icon: 'route', image: img('how-phone'), title: 'Picture, then steps', text: 'The policy cards come before the four steps, so the broker review is seen first.' },
          { label: 'Proof', icon: 'shield', image: img('proof-phone'), title: 'One quote at a time', text: 'Each quote card takes the full width.' },
          { label: 'Early access', icon: 'users', image: img('pricing-phone'), title: 'Design Partner first', text: 'The open programme is the first card; the placeholder plans follow.' },
          { label: 'Closing', icon: 'mail', image: img('book-phone'), title: 'One field', text: 'Email and Start the conversation, full width.' },
        ]} />
      ) },
      { title: 'Try it', icon: 'play', text: 'The live page runs in the browser: read it as a broker would, from the headline to the Design Partner card.', ratios: AUTO, figure: (
        <Vx fam="timeline" p={P}><a className="a-btn" href={PROTOTYPE} target="_blank" rel="noreferrer">Try the live prototype <Ico n="external" s /></a></Vx>
      ) },
      { title: 'Not proven yet', icon: 'alert', text: 'What this proposal cannot claim, in the order I would fix it.', ratios: AUTO, figure: (
        <LimitsV06 p={P} last="Real brokers" tests={[
          { icon: 'image', title: 'Real product screens', text: 'Every workspace picture is drawn from DataBraid’s words. Swap each one for a real screen of DataBraid Workspace.' },
          { icon: 'quote', title: 'Names on the quotes', text: 'The three quotes are real but unnamed. Add the broker and brokerage, with their permission, or keep the blanks.' },
          { icon: 'users', title: 'Testing with brokers', text: 'The reader is my reading. Show the page to five brokerage principals and servicing leads, and see whether they can say what DataBraid does.' },
        ]} />
      ) },
    ],
  },
]

export function CaseStudy25() {
  return (
    <ConceptStudy
      prototype={PROTOTYPE}
      title="DataBraid"
      summary="Insurance brokers hop between carrier portals, each with its own login, and type the same client details again. DataBraid’s answer is one workspace for any carrier, but databraid.ai only tells that story, with one diagram. This is my unsolicited redesign that shows the workspace, using only DataBraid’s own words."
      meta={['Redesign proposal, not commissioned', '2026 · Insurance brokerage software · marketing website']}
      theme={{ '--q-metric': '#FDE6E7', '--cs-next': '#D9000D', '--cs-next-hover': '#B3000B' } as CSSProperties}
      hero={<><img className="cs-media ac-shot cs25-wide" src={`${BASE}/hero-desktop.webp`} width={1440} height={760} alt={ALT['hero-desktop']} /><img className="cs-media ac-shot cs25-narrow" src={`${BASE}/hero-phone-top.webp`} width={390} height={491} alt={ALT['hero-phone-top']} /></>}
      role={ROLE}
      v10={{ p: P, heroLabel: 'Proposed home', metaIcons: ['edit', 'calendar'],
        tools: [{ logo: 'figma', label: 'Figma' }, { logo: 'claude', label: 'Claude Code' }],
        icons: { glance: 'route' } }}
      glance={{ summary: 'Left: their four pains, named in DataBraid’s own problem line. Right: their four How DataBraid Works steps. The small lines under each are my shorthand.', more: [
        { title: 'The site today', icon: 'alert', text: 'The second problem, and the reason for this work.', ratios: AUTO, figure: (
          <ProblemV02 p={P} pill={{ icon: 'alert', text: 'databraid.ai today' }} title="It tells. It doesn’t show."
            body="A thin HubSpot page: a headline, plain paragraphs and one diagram of portals and BMS flowing into DataBraid. A broker never sees the workspace they would use."
            tags={[{ icon: 'type', text: 'Text' }, { icon: 'layers', text: 'One diagram' }, { icon: 'minus', text: 'No product screens' }]}
            quoteLabel="Their headline, kept" quote="One Workspace. Any Carrier."
            note={{ icon: 'info', text: 'Captured 28 Dec 2026' }} image={img('old-desktop')} />
        ) },
        { title: 'My role', icon: 'user', ratios: [], text: ROLE },
      ], bento: (
        <ProblemV06 p={P} win="One Workspace. Any Carrier." pile={[
          { icon: 'window', title: 'Carrier portals', small: 'One per carrier' },
          { icon: 'key', title: 'Different credentials', small: 'A login for each', warn: true },
          { icon: 'edit', title: 'Duplicate data entry', small: 'The same details, typed again', warn: true },
          { icon: 'route', title: 'Different workflows', small: 'A new process at every portal' },
        ]} rows={[
          { icon: 'layers', title: 'Work across carriers', small: 'One broker experience' },
          { icon: 'doc', title: 'Work from current carrier information', small: 'Closer to the work' },
          { icon: 'bolt', title: 'Reduce the friction', small: 'Less navigation and re-entry' },
          { icon: 'check', title: 'Keep the broker in control', small: 'Brokers make the decisions' },
        ]} />
      ) }}
      chapters={chapters}
      sections={sections}
    />
  )
}
