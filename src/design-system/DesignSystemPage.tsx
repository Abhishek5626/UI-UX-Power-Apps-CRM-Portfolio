import { useEffect, useState, type CSSProperties, type ReactNode } from 'react'
import { useTheme } from '../theme.tsx'
import './design-system.css'
import './design-system-page.css'
import { Vx, Ico } from '../components/variants/parts.tsx'

/* The design-system reference, laid out like m3.material.io: a left rail of pages, each component page has
   Overview / Specs / Guidelines tabs. Route: #/design-system/<page>/<tab>. */

type Spec = [part: string, value: string, token: string]
type Doc = {
  id: string; name: string; group: 'Start' | 'Foundations' | 'Components'; summary: string
  overview: ReactNode; specs?: Spec[]; dos?: string[]; donts?: string[]; replaces?: string
}

const Arrow = () => <svg viewBox="0 0 16 16" fill="none" stroke="currentColor" strokeWidth="1.6" strokeLinecap="round" strokeLinejoin="round" aria-hidden><path d="M3 8h10M9 4l4 4-4 4" /></svg>
const Plus = () => <svg viewBox="0 0 16 16" fill="none" stroke="currentColor" strokeWidth="1.6" strokeLinecap="round" aria-hidden><path d="M8 3v10M3 8h10" /></svg>
const Close = () => <svg viewBox="0 0 20 20" fill="none" stroke="currentColor" strokeWidth="1.6" strokeLinecap="round" aria-hidden><path d="M5 5l10 10M15 5L5 15" /></svg>

const Stage = ({ children, label }: { children: ReactNode; label?: string }) => (
  <figure className="dsp-stage">{children}{label ? <figcaption className="ds-label">{label}</figcaption> : null}</figure>
)

function GlassTabs({ items, pressed }: { items: string[]; pressed?: boolean }) {
  const [on, setOn] = useState(0)
  return <div className="ds-glass-tabs" role={pressed ? 'group' : 'tablist'}>{items.map((t, i) => <button key={t} role={pressed ? undefined : 'tab'} aria-selected={pressed ? undefined : on === i} aria-pressed={pressed ? on === i : undefined} onClick={() => setOn(i)}>{t}</button>)}</div>
}
function SubTabs({ items }: { items: string[] }) {
  const [on, setOn] = useState(0)
  return <div className="ds-subtabs" role="group">{items.map((t, i) => <button key={t} aria-pressed={on === i} onClick={() => setOn(i)}>{t}</button>)}</div>
}
function Switch() {
  const [on, setOn] = useState(true)
  return <button className="ds-switch" role="switch" aria-checked={on} aria-label="Dark mode" onClick={() => setOn(!on)} />
}

const TYPE: [role: string, desk: string, tab: string, phone: string, weight: number, track: string, colour: string, use: string][] = [
  ['display', '40 / 44', '34 / 40', '30 / 36', 600, '−2.2%', 'text-primary', 'Page and hero titles. One per screen.'],
  ['headline', '28 / 34', '24 / 30', '22 / 28', 600, '−2.1%', 'text-primary', 'Chapter headings in a case study, section titles on home.'],
  ['title-lg', '21 / 28', '19 / 26', '18 / 24', 600, '−1.7%', 'text-primary', 'Block headings inside a chapter; dialog titles.'],
  ['title-md', '17 / 24', '17 / 24', '16 / 22', 600, '−1.3%', 'text-primary', 'Card titles, list-item titles. Text inside a card is body-md: never as big or bold as its title.'],
  ['body-lg', '17 / 26', '17 / 26', '16 / 24', 400, '−1.1%', 'text-secondary', 'Running text and the lead line under a heading.'],
  ['body-md', '14 / 20', '14 / 20', '14 / 20', 400, '−0.6%', 'text-secondary', 'Text inside cards; button and glass-tab labels (at 500).'],
  ['label', '12 / 16', '12 / 16', '13 / 16', 500, '0', 'text-tertiary', 'Meta, captions, tags, badges, axis labels. The floor: nothing smaller.'],
]

const COLOURS: [token: string, light: string, dark: string, use: string][] = [
  ['text-primary', '#1D1D1F', '#F5F5F7', 'Headings, titles, key numbers'],
  ['text-secondary', '#515154', '#C7C7CC', 'Body and supporting text'],
  ['text-tertiary', '#66666B', '#98989D', 'Labels, meta, captions (AA on white, page and chips)'],
  ['text-on-accent', '#FFFFFF', '#FFFFFF', 'Text on the accent fill'],
  ['surface-page', '#F5F5F7', '#000000', 'Page background'],
  ['surface-card', '#FFFFFF', '#1C1C1E', 'Cards, dialogs, drawers'],
  ['surface-tile', '#F5F5F7', '#2C2C2E', 'Filled cards, sub tabs, tracks'],
  ['border-subtle', '0 0 0 / 8%', '255 / 10%', 'Dividers, card edges'],
  ['border-strong', '#D2D2D7', '#424245', 'Secondary button, outlined card'],
  ['accent', '#2A45C8', '#6F86F0', 'Primary button, selected state, focus ring, links'],
]

const DOCS: Doc[] = [
  {
    id: 'overview', name: 'Overview', group: 'Start', summary: 'One set of names, roles and components for the whole portfolio, case studies and mock screens included.',
    overview: <>
      <section className="dsp-section">
        <h2 className="ds-headline">Why this exists</h2>
        <p className="ds-body-lg">An audit of every page (home, All Projects, How I Work and each chapter of every case study) found the same few controls drawn many different ways. The counts include product mock screens, which keep each client’s own design; the system covers the portfolio’s own interface.</p>
        <div className="dsp-grid-3">
          {[['73', 'Buttons', '3 buttons × 2 sizes, plus an icon button in 3 sizes'], ['100', 'Pills, tags and badges', 'Tag, badge and counter: three parts, three jobs'], ['13', 'Tabs and toggles', 'Glass tabs for sections, sub tabs for the row below']].map(([n, what, to]) => (
            <div key={what} className="ds-card"><span className="ds-label">{what} today</span><p className="dsp-big">{n}<span className="ds-body-md"> looks</span></p><p className="ds-body-md dsp-after">{to}</p></div>
          ))}
        </div>
      </section>
      <section className="dsp-section">
        <h2 className="ds-headline">Principles</h2>
        <ol className="dsp-list">
          <li><b className="ds-title-md">Name by job, not by look.</b><span className="ds-body-md">“Pill” is a shape. A section switch is a glass tab, the choice under it a sub tab, a topic a tag, a status a badge, a number a counter.</span></li>
          <li><b className="ds-title-md">Three text colours, no more.</b><span className="ds-body-md">Medium and Spotify both use one colour for headings and body; hierarchy comes from size and weight. We keep three levels: primary, secondary, tertiary.</span></li>
          <li><b className="ds-title-md">One scale, every surface.</b><span className="ds-body-md">Seven text roles cover the site and the mock screens inside case studies. Nothing below 12px.</span></li>
          <li><b className="ds-title-md">Two levels of tabs, everywhere.</b><span className="ds-body-md">Glass tabs pick a section; sub tabs pick within it. All Projects, How I Work and every case study use the same pair.</span></li>
          <li><b className="ds-title-md">The accent is the project’s.</b><span className="ds-body-md">Components read <code>--sys-accent</code>. A case study swaps in its own colour; the component never changes shape.</span></li>
        </ol>
      </section>
      <section className="dsp-section">
        <h2 className="ds-headline">Built on</h2>
        <div className="dsp-grid-3">
          {[['Material 3', 'Role names (display, headline, title, body, label), state layers, the page layout of this site.'], ['Spotify Encore', 'Text base / subdued colour pairing, Primary / Secondary / Tertiary buttons, NavPill vs Tag.'], ['Medium', 'One dark grey for headings and body (#242424), one grey for meta (#6B6B6B); a 680px reading column.']].map(([t, d]) => (
            <div key={t} className="ds-card is-outlined"><h3 className="ds-title-md">{t}</h3><p className="ds-body-md">{d}</p></div>
          ))}
        </div>
      </section>
    </>,
  },
  {
    id: 'naming', name: 'Naming', group: 'Start', summary: 'The words we use, matched to what Material, Carbon, Primer, Polaris and shadcn call the same things.',
    overview: <section className="dsp-section">
      <table className="dsp-table">
        <thead><tr><th>We call it</th><th>Job</th><th>Not</th><th>Same as</th></tr></thead>
        <tbody>
          {[['Button', 'Starts an action', 'CTA, link-button', 'Material, Carbon, Polaris, shadcn'], ['Icon button', 'An action shown by an icon only', 'round button, glass button', 'All systems'], ['Glass tabs', 'Switches between sections', 'segmented control, pills', 'Spotify NavPill, Apple segmented control'], ['Sub tabs', 'Picks within a section; one on at a time', 'chips, filters', 'Material secondary tabs'], ['Tag', 'Names a topic or attribute; not clickable', 'pill, lozenge', 'Carbon, Atlassian, Spotify'], ['Badge', 'Shows a status', 'pill, label, lozenge', 'Polaris, shadcn'], ['Counter', 'Shows a count', 'badge, bubble', 'Primer CounterLabel'], ['Switch', 'Turns a setting on or off', 'toggle', 'Material, shadcn'], ['Navigation button', 'Opens the site menu', 'FAB, hamburger', 'Material FAB menu'], ['Text field', 'Takes typed input', 'input, search bar', 'All systems'], ['Avatar', 'Shows a person', 'profile pic', 'All systems'], ['List row', 'One item in a list; can be current', 'TOC item, menu item', 'Material list item'], ['Card', 'Groups one subject: elevated, filled, outlined', 'tile, box, panel', 'Material'], ['Drawer', 'Case study panel over the page', 'modal, overlay', 'Atlassian, shadcn'], ['Sheet', 'How I Work, All Projects: a dialog that rises from the bottom', 'modal, popup', 'Apple, Material'], ['Tooltip', 'Hover hint, no controls inside', 'popover', 'All systems']].map((r) => <tr key={r[0]}>{r.map((c, i) => <td key={i} className={i ? 'ds-body-md' : 'ds-title-md'}>{c}</td>)}</tr>)}
        </tbody>
      </table>
      <p className="ds-label dsp-note">Tokens follow <code>--sys-&lt;category&gt;-&lt;role&gt;</code> (e.g. <code>--sys-text-secondary</code>); text sizes are <code>--fs-&lt;role&gt;</code> and <code>--lh-&lt;role&gt;</code>; classes are <code>.ds-&lt;component&gt;</code> with <code>.is-&lt;variant&gt;</code>.</p>
    </section>,
  },
  {
    id: 'typography', name: 'Typography', group: 'Foundations', summary: 'Inter with optical sizing, seven roles. Semibold headings, regular text, tighter tracking as size grows (Apple’s approach). Three breakpoints: phone ≤760, tablet 761–1199, desktop ≥1200.',
    overview: <section className="dsp-section">
      <div className="dsp-type">
        {TYPE.map(([role, desk, tab, phone, w, track, colour, use]) => (
          <div key={role} className="dsp-type-row">
            <p className={`ds-${role} dsp-type-sample`}>{role === 'label' ? 'Q2 2025 · Sole designer' : role.startsWith('body') ? 'People stopped checking the sheet because it lied.' : 'Fewer missed alerts'}</p>
            <dl className="dsp-type-meta">
              <div><dt className="ds-label">Role</dt><dd className="ds-title-md">{role}</dd></div>
              <div><dt className="ds-label">Desktop</dt><dd className="ds-body-md">{desk}</dd></div>
              <div><dt className="ds-label">Tablet</dt><dd className="ds-body-md">{tab}</dd></div>
              <div><dt className="ds-label">Phone</dt><dd className="ds-body-md">{phone}</dd></div>
              <div><dt className="ds-label">Weight · tracking · colour</dt><dd className="ds-body-md">{w} · {track} · {colour}</dd></div>
            </dl>
            <p className="ds-body-md dsp-type-use">{use}</p>
          </div>
        ))}
      </div>
    </section>,
    specs: [['Font', 'Inter, optical sizing on; SF Pro / Segoe UI fallback', '--font-family'], ['Size + line height', 'per role, above', '--fs-<role> / --lh-<role>'], ['Tracking', 'per role: −2.2% at 40px down to 0 at 12px', '--ls-<role>'], ['Weight', 'headings and titles 600, text 400, labels 500', '--fw-heading / -title / -body / -label'], ['Measure', '68ch max for body-lg', '—'], ['Numbers', 'tabular figures in tables and counters', 'font-variant-numeric']],
    dos: ['Use the role that matches the element’s job, not the size you want.', 'Let size and weight carry hierarchy; keep headings and body in the same family.'],
    donts: ['Set a px size in a component. Point it at a role.', 'Go below 12px, even in mock screens. Scale the mock instead.', 'Use a serif or mono face for numbers or labels.'],
    replaces: 'h1–h6, b1–b4, lead, subtitle, quote, overline, micro: 19 names for 7 sizes.',
  },
  {
    id: 'colour', name: 'Colour', group: 'Foundations', summary: 'Roles, not hex codes. Three text levels, three surfaces, two borders, one accent, four status tones.',
    overview: <section className="dsp-section">
      <div className="dsp-swatches">
        {COLOURS.map(([t, l, d, use]) => (
          <div key={t} className="dsp-swatch">
            <span className="dsp-chip-colour" style={{ background: `var(--sys-${t})` }} />
            <div><p className="ds-title-md">{t}</p><p className="ds-label">{l} · {d}</p><p className="ds-body-md">{use}</p></div>
          </div>
        ))}
      </div>
      <h2 className="ds-title-lg dsp-sub">Status tones</h2>
      <div className="dsp-row">{(['success', 'info', 'warning', 'danger'] as const).map((t) => <span key={t} className={`ds-badge is-${t}`}>{t}</span>)}</div>
    </section>,
    specs: [['Token pattern', '--sys-<category>-<role>', '—'], ['Dark mode', 'same names, values swap under html[data-theme=dark]', '—'], ['Project accent', 'case studies set --sys-accent to the project colour', '--sys-accent'], ['Contrast', 'text-secondary 7.9:1, text-tertiary 5.6:1 on card', 'WCAG AA']],
    dos: ['Pick the role (text-secondary), never the hex.', 'Use the soft tone for fills and the strong tone for text of the same status.'],
    donts: ['Give headings a different colour from body for emphasis. Use size.', 'Use the accent for decoration; it means “you can act here”.'],
    replaces: 'Two text sets (#121212 / #666 on home, #111317 / #4A4E56 / #62666E in case studies) and dozens of one-off landing-* and cs-* colours.',
  },
  {
    id: 'shape', name: 'Shape', group: 'Foundations', summary: 'Corners shrink as things nest. Controls are fully round.',
    overview: <section className="dsp-section"><div className="dsp-row dsp-shapes">
      {[['none', 0], ['xs', 6], ['sm', 8], ['md', 12], ['lg', 12], ['xl', 18], ['sheet', 24], ['full', 999]].map(([n, v]) => <div key={n} className="dsp-shape"><span style={{ borderRadius: v as number }} /><p className="ds-title-md">{n}</p><p className="ds-label">{v === 999 ? 'pill' : `${v}px`}</p></div>)}
    </div></section>,
    specs: [['Buttons, glass tabs, tags, badges, switch', 'full', '--sys-radius-full'], ['Sub tabs', 'sm · 8px', '--sys-radius-sm'], ['Code, small marks', 'xs · 6px', '--sys-radius-xs'], ['Boxes inside tiles', 'sm · 8px', '--sys-radius-sm'], ['Tiles, list rows, media in cards', 'md · 12px', '--sys-radius-md'], ['Filled and outlined cards, text field', 'lg · 12px', '--sys-radius-lg'], ['Drawer, sheet', '24px', '—'], ['Elevated cards', 'xl · 18px', '--sys-radius-xl'], ['Inside a box', 'never larger than the box around it, less its padding', '—']],
    replaces: 'Pills drawn with 999, 100, 99 and 50px; status chips with 6 and 8px.',
  },
  {
    id: 'spacing', name: 'Spacing', group: 'Foundations', summary: 'A 4px base and one rule: the space inside a group is always smaller than the space around it.',
    overview: <>
      <section className="dsp-section">
        <h2 className="ds-headline">Internal ≤ external</h2>
        <p className="ds-body-lg dsp-lead">A heading sits closer to its own text than to the block above it, so the eye reads it as the start of what follows. Each step out uses a bigger gap. Equal gaps everywhere flatten the page.</p>
        <div className="dsp-ladder">
          <div className="ds-card"><span className="ds-label">Problem · chapter 1</span><h3 className="ds-headline">Agents fail quietly</h3><p className="ds-body-lg">Most failures were wrong answers, not crashes.</p></div>
          <ol className="dsp-ladder-key">
            {[['4', 'label → title, title → text in one item'], ['8', 'block title → its text'], ['12', 'chapter heading → lead; icon → text'], ['16', 'card to card; sections in a card'], ['20', 'block heading → its content'], ['40', 'block → block'], ['48', 'chapter → Previous / Next row']].map(([n, t]) => <li key={n}><b className="ds-title-md">{n}</b><span className="ds-body-md">{t}</span></li>)}
          </ol>
        </div>
      </section>
      <section className="dsp-section">
        <h2 className="ds-headline">Three kinds of space</h2>
        <div className="dsp-grid-3">
          {[['Inset', 'Padding inside a box. Cards 24 on desktop, 20 on tablets, 16 on phones; buttons “squish”: 0 20, less above than beside.'], ['Stack', 'The vertical gap between things one under another: the ladder above.'], ['Inline', 'The gap between things side by side: 4 between tabs and tags, 8 between an icon and its label, 12 between buttons.']].map(([t, d]) => <div key={t} className="ds-card is-outlined"><h3 className="ds-title-md">{t}</h3><p className="ds-body-md">{d}</p></div>)}
        </div>
      </section>
      <section className="dsp-section">
        <h2 className="ds-headline">Steps</h2>
        <div className="dsp-spaces">
          {[1, 2, 3, 4, 5, 6, 8, 10, 12].map((n) => <div key={n}><span style={{ width: n * 4 }} /><p className="ds-title-md">space-{n}</p><p className="ds-label">{n * 4}px</p></div>)}
        </div>
      </section>
    </>,
    specs: [['Text group (label, title, text)', '4', '--sys-space-1'], ['Block title → text', '8', '--sys-space-2'], ['Heading → lead; icon → text; inside a card', '12', '--sys-space-3'], ['Card → card; card sections', '16', '--sys-space-4'], ['Block heading → content', '24 · tablet 20 · phone 16', '--sys-head-gap'], ['Card padding', '24 · tablet 20 · phone 16', '--sys-card-pad'], ['Block → block', '48 · tablet 40 · phone 32', '--sys-block-gap'], ['Page sides', '48 · tablet 32 · phone 16, equal left and right', '--sys-page-pad'], ['Breakpoints', 'phone ≤ 760 · tablet 761–1199 · desktop ≥ 1200', '—'], ['Tap target', 'at least 44 × 44', '--sys-control-touch'], ['Line height', 'part of the gap: measure box to box, not baseline', '—']],
    dos: ['Pick the gap by relationship, not by eye.', 'Make the gap above a heading larger than the gap below it.'],
    donts: ['Use the same gap at two levels; that flattens the hierarchy.', 'Add a one-off gap (6, 10, 22, 42) for one block.'],
    replaces: 'Card title → text at 2, 4 and 8; label → title at 0–20; blocks 42 apart on desktop and 40 on phones; the Next row 92 below the chapter.',
  },
  {
    id: 'elevation', name: 'Elevation & motion', group: 'Foundations', summary: 'Two shadow levels and three durations. Motion is short and eases out.',
    overview: <section className="dsp-section"><div className="dsp-grid-3">
      {[0, 1, 2].map((n) => <div key={n} className="dsp-elev" style={{ boxShadow: `var(--sys-elevation-${n})` }}><p className="ds-title-md">level {n}</p><p className="ds-label">{['flat: tiles, filled cards', 'cards, icon buttons', 'drawers, tooltips, menus'][n]}</p></div>)}
    </div></section>,
    specs: [['Short', '150ms · hover, press', '--sys-duration-short'], ['Medium', '250ms · switches, tabs', '--sys-duration-medium'], ['Long', '400ms · drawers', '--sys-duration-long'], ['Standard easing', 'cubic-bezier(.2,0,0,1)', '--sys-ease-standard'], ['Emphasized easing', 'cubic-bezier(.05,.7,.1,1) · entering', '--sys-ease-emphasized'], ['Hover / pressed layer', '8% / 12% of the content colour', '--sys-state-*']],
    donts: ['Loop a pulse or shimmer on still content.', 'Animate anything when the visitor asks for reduced motion.'],
  },
  {
    id: 'button', name: 'Button', group: 'Components', summary: 'Starts an action. Primary for the one main action on a screen, secondary beside it, ghost for low-stakes actions.',
    overview: <>
      <Stage label="Primary · Secondary · Ghost"><div className="dsp-row"><a className="ds-button" href="#/design-system/button">Try the live prototype <Arrow /></a><button className="ds-button is-secondary">Download resume</button><button className="ds-button is-ghost">Play again</button></div></Stage>
      <Stage label="Small (32) · disabled"><div className="dsp-row"><button className="ds-button is-sm"><Plus /> Add</button><button className="ds-button is-secondary is-sm">Cancel</button><button className="ds-button" disabled>Sending…</button></div></Stage>
    </>,
    specs: [['Height', '40 · small 32', '--sys-control-md / -sm'], ['Side padding', '20 · small 16 · ghost 12', '—'], ['Corner', 'full', '--sys-radius-full'], ['Label', 'body-md, 500', '--fs-body-md'], ['Icon', '16, gap 8, after the label', '--sys-space-2'], ['Primary fill', 'accent / text-on-accent', '--sys-accent'], ['Secondary', 'card fill, 1px border-strong, text-primary', '--sys-border-strong'], ['Hover · pressed', '8% · 12% layer, press scales to .98', '--sys-state-*'], ['Focus', '2px accent ring, 2px offset', '--sys-focus'], ['Disabled', '38% opacity', '--sys-state-disabled'], ['Phone touch target', 'a lone small button grows to 44 tall', '—']],
    dos: ['One primary button per view.', 'Start the label with a verb: “Open the prototype”.', 'Keep the arrow for buttons that leave the page.'],
    donts: ['Use black for the primary fill; it is the project accent.', 'Stretch the height to fit a layout (39, 44): pick 40 or 32.'],
    replaces: 'a-btn at 44px in the opener, the ask-dock buttons at 38, cert-view as a tinted pill, jb-run at 28.',
  },
  {
    id: 'icon-button', name: 'Icon button', group: 'Components', summary: 'An action shown by an icon alone: close, theme, menu. Always has an accessible name.',
    overview: <Stage label="Large (48) · default (40) · small (32)"><div className="dsp-row"><button className="ds-icon-button is-lg" aria-label="Menu"><Plus /></button><button className="ds-icon-button" aria-label="Close"><Close /></button><button className="ds-icon-button" aria-label="Add"><Plus /></button><button className="ds-icon-button is-sm" aria-label="Close"><Close /></button></div></Stage>,
    specs: [['Size', 'large 48 (nav button; 40 on phones) · 40 · small 32', '--sys-control-*'], ['Icon', '20 · small 16', '—'], ['Fill', 'glass: surface-glass + 14px blur', '--sys-surface-glass'], ['Shadow', 'level 1', '--sys-elevation-1'], ['Corner', 'full', '--sys-radius-full']],
    dos: ['Give it aria-label: “Close case study”.', 'Keep the hit area 40 even when the icon is small.'],
    donts: ['Use an icon button for an action people would not recognise from the icon alone.'],
    replaces: 'The nav button at 46.8 / 38px; drawer and dialog close buttons already match.',
  },
  {
    id: 'tag', name: 'Tag', group: 'Components', summary: 'Names a topic, role or date. Not clickable.',
    overview: <>
      <Stage label="Neutral · accent"><div className="dsp-row"><span className="ds-tag">Sole designer</span><span className="ds-tag">Q2 2025 – Q3 2025</span><span className="ds-tag is-accent">Fintech</span></div></Stage>
      <Stage label="On media (over video and images)"><div className="dsp-row dsp-media"><span className="ds-tag is-on-media">iOS</span><span className="ds-tag is-on-media">Case study</span></div></Stage>
    </>,
    specs: [['Height', '26', '—'], ['Side padding', '10', '—'], ['Corner', 'full', '--sys-radius-full'], ['Label', 'label, 500', '--fs-label'], ['Fill', 'surface-tile / text-secondary; accent-soft / accent-ink', '—']],
    dos: ['Keep tags to 1–3 words.'],
    donts: ['Add a hover state: tags do nothing.', 'Use colour to mean status; that is a badge.'],
    replaces: 'how-i-work-tag (24px, square corners). Same as the case-study a-pill.',
  },
  {
    id: 'badge', name: 'Badge', group: 'Components', summary: 'Shows a status: live, in progress, completed, at risk. A dot and a word, in one of four tones.',
    overview: <Stage label="Neutral · success · info · warning · danger"><div className="dsp-row"><span className="ds-badge">Draft</span><span className="ds-badge is-success">Completed</span><span className="ds-badge is-info">Live</span><span className="ds-badge is-warning">In progress</span><span className="ds-badge is-danger">Firing</span></div></Stage>,
    specs: [['Height', '22', '—'], ['Side padding', '8', '—'], ['Corner', 'full', '--sys-radius-full'], ['Border', '1px, 16% of the tone', '—'], ['Dot', '6, currentColor', '—'], ['Label', 'label, 500', '--fs-label'], ['Tones', 'soft fill + strong text of one status', '--sys-<status>(-soft)']],
    dos: ['Pair the colour with a word; colour alone fails colour-blind readers.'],
    donts: ['Drop the dot; the dot and the tinted edge are what tell a badge from a tag.'],
    replaces: 'cert-chip (28px, square corners). Built from the existing lozenge, the Shipped-badge family.',
  },
  {
    id: 'counter', name: 'Counter', group: 'Components', summary: 'A number beside a label: unread, items in a list, step number.',
    overview: <Stage label="Soft · strong"><div className="dsp-row"><span className="ds-counter">4</span><span className="ds-counter is-strong">12</span></div></Stage>,
    specs: [['Size', '18 tall, min 18 wide', '—'], ['Corner', 'full', '--sys-radius-full'], ['Label', 'label, 500, tabular', '--fs-label'], ['Soft', 'accent-soft / accent-ink', '—'], ['Strong', 'accent / text-on-accent', '—']],
    replaces: 'sf-layer-num, sr-part-num, tf-check-num, a-check (20–28px, three fills).',
  },
  {
    id: 'glass-tabs', name: 'Glass tabs', group: 'Components', summary: 'Picks a section. The top row of How I Work and All Projects, and the Overview / Specs / Guidelines row on this page.',
    overview: <>
      <Stage label="Sections (tab list)"><GlassTabs items={['How I Work', 'Process', 'I Work Best Where', 'Certificates']} /></Stage>
      <Stage label="Glass tabs with sub tabs below: the All Projects pattern"><div className="dsp-stack"><GlassTabs pressed items={['All work', 'Freelance', 'KPMG']} /><SubTabs items={['All', 'E-Comm', 'SaaS', 'Fintech', 'Health']} /></div></Stage>
    </>,
    specs: [['Track', 'glass: surface-glass, 14px blur, padding 4', '--sys-surface-glass'], ['Corner', 'full, track and tab', '--sys-radius-full'], ['Tab', '36 tall, 14 side padding, gap 4', '—'], ['Label', 'body-md, 500; secondary → primary when on', '--fs-body-md'], ['On', 'surface-card fill, small shadow', '--sys-surface-card'], ['Hover', 'card fill at 60%', '—'], ['Phone', 'one line, scrolls sideways; the picked tab scrolls into view', '—'], ['Role', 'tablist / tab when it swaps panels; group / aria-pressed when it filters', '—']],
    dos: ['Use one row of glass tabs per view, at the top.', 'Put the narrower choice in sub tabs right below it.'],
    donts: ['Stack two rows of glass tabs.', 'Use glass tabs inside a card; that is a sub-tab job.'],
    replaces: 'An underline-tab version tried on 18 Dec; the glass pick from round 12 stays the one tab look.',
  },
  {
    id: 'sub-tabs', name: 'Sub tabs', group: 'Components', summary: 'Picks one option inside a section: a project type, a certificate area, a step in a case-study figure.',
    overview: <>
      <Stage label="Neutral off, accent-soft on"><SubTabs items={['All', 'UI UX', 'RELEX', 'Supply chain']} /></Stage>
      <Stage label="Inside a case study the project colour drives the on state"><div className="dsp-accent-demo"><SubTabs items={['Build flow', 'Research flow', 'Wireframe']} /></div></Stage>
    </>,
    specs: [['Track', 'the glass-tab track: surface-glass, blur, padding 4; corner 19 (a pill on one line, rounded when it wraps)', '--sys-glass-edge'], ['Height', '30', '—'], ['Side padding', '10, gap 4', '—'], ['Corner', 'sm · 8', '--sys-radius-sm'], ['Label', 'label, 500', '--fs-label'], ['Off', 'surface-tile / text-secondary', '--sys-surface-tile'], ['On', 'accent-soft / accent-ink (project colour in case studies)', '--sys-accent-soft'], ['Desktop', 'wraps to a second line when it does not fit', '—'], ['Phone', 'one line, scrolls sideways', '—'], ['Role', 'group + aria-pressed, or tab when it swaps a panel', '—']],
    dos: ['Keep labels to one or two words.', 'Start with “All” when the row filters a list.'],
    donts: ['Round them fully; the 8px corner tells them apart from glass tabs and tags.'],
    replaces: 'The case-study a-seg (a 36px grey track with white segments) in every figure that picks a step or a view.',
  },
  {
    id: 'navigation', name: 'Navigation button', group: 'Components', summary: 'The floating “+” that opens the site menu: home, All Projects, How I Work, résumé. On phones it slides away while you scroll down and returns when you scroll up.',
    overview: <Stage label="Closed · open"><div className="dsp-row"><button className="ds-icon-button is-lg" aria-label="Open menu"><Plus /></button><button className="ds-icon-button is-lg" aria-label="Close menu"><Close /></button></div></Stage>,
    specs: [['Size', '48 desktop · 40 phone', '--sys-control-lg / -md'], ['Shape', 'circle, glass', '--sys-surface-glass'], ['Icon', '“+” turns 45° into “×” when open', '--sys-duration-medium'], ['Place', 'bottom left, 16 from the edges', '--sys-space-4'], ['Tap area', '48 on phones, larger than the drawn circle', '—']],
    dos: ['Keep it the only floating button on a screen.'],
    donts: ['Hide it while the menu is open.'],
    replaces: 'A 46.8px face on desktop and 38px on phones.',
  },
  {
    id: 'drawer', name: 'Drawer', group: 'Components', summary: 'Holds one case study over the home page. Full screen and rising from the bottom on phones.',
    overview: <Stage label="Desktop: inset 12, corner 24 · phone: full screen"><div className="dsp-row dsp-frames"><div className="dsp-frame"><div className="dsp-frame-drawer" /></div><div className="dsp-frame is-phone"><div className="dsp-frame-drawer is-full" /></div></div></Stage>,
    specs: [['Desktop', 'inset 12 from the window, corner 24', '—'], ['Phone', 'full screen, slides up; no inset', '—'], ['Surface', 'surface-page', '--sys-surface-page'], ['Top bar', 'icon buttons: close, theme, live prototype', '.ds-icon-button'], ['Inside', 'chapter list on the left (desktop), Next chapter button at the end', '.ds-list-row'], ['Motion', '400ms, emphasized easing in', '--sys-duration-long']],
    dos: ['Close with Esc, the close button or the back gesture.'],
    donts: ['Open a drawer from inside a drawer; switch its content instead.'],
  },
  {
    id: 'sheet', name: 'Sheet', group: 'Components', summary: 'How I Work and All Projects: a dialog that rises from the bottom, with glass tabs at the top.',
    overview: <Stage label="Desktop: centred, corner 24 · phone: full screen"><div className="dsp-row dsp-frames"><div className="dsp-frame"><div className="dsp-frame-sheet"><span className="ds-glass-tabs dsp-mini"><b /><b /><b /></span></div></div><div className="dsp-frame is-phone"><div className="dsp-frame-sheet is-full"><span className="ds-glass-tabs dsp-mini"><b /><b /></span></div></div></div></Stage>,
    specs: [['Desktop', 'centred, inset 12, corner 24', '—'], ['Phone', 'full screen, slides up', '—'], ['Header', 'glass tabs, then the theme switch and close button on the right', '.ds-glass-tabs'], ['Backdrop', 'page dims to 28% black', '--ask-backdrop'], ['Role', 'dialog, focus kept inside', '—']],
  },
  {
    id: 'list-row', name: 'List row', group: 'Components', summary: 'One item in a list: the chapters of a case study. The current one is tinted.',
    overview: <Stage label="Default · current"><div className="dsp-list-demo"><a className="ds-list-row" href="#/design-system/list-row"><b>1</b><span>Why it started</span><span>An Excel sheet nobody trusted</span></a><a className="ds-list-row" href="#/design-system/list-row" aria-current="true"><b>2</b><span>Research</span><span>Stakeholders and what they needed</span></a></div></Stage>,
    specs: [['Padding', '12', '--sys-space-3'], ['Corner', 'md · 12', '--sys-radius-md'], ['Number', 'label, tabular, tertiary', '--fs-label'], ['Title', 'body-lg, 500, primary', '--fs-body-lg'], ['Detail', 'label, tertiary', '--fs-label'], ['Current', 'accent-soft fill (project colour)', '--sys-accent-soft']],
  },
  {
    id: 'text-field', name: 'Text field', group: 'Components', summary: 'Takes a typed question: the Ask box.',
    overview: <Stage label="Rest · focused when you click in"><div className="dsp-field-demo"><label className="ds-field"><input placeholder="What have you shipped recently?" aria-label="Ask a question" /><button className="ds-icon-button" aria-label="Send"><Arrow /></button></label></div></Stage>,
    specs: [['Height', '48', '—'], ['Corner', 'lg · 12', '--sys-radius-lg'], ['Padding', '16 left, 8 right', '—'], ['Text', 'body-md; placeholder tertiary', '--fs-body-md'], ['Rest', '1px border-strong', '--sys-border-strong'], ['Focus', '2px accent', '--sys-accent'], ['Send', 'icon button 32, accent fill', '.ds-icon-button']],
    dos: ['Write the placeholder as an example question.'],
    donts: ['Use the placeholder as the only label; give it aria-label.'],
    replaces: 'The Ask box at 46px with a 16px corner.',
  },
  {
    id: 'avatar', name: 'Avatar', group: 'Components', summary: 'Shows a person: the assistant in the Ask panel.',
    overview: <Stage label="40 · 28"><div className="dsp-row"><span className="ds-avatar">AK</span><span className="ds-avatar is-sm">AK</span></div></Stage>,
    specs: [['Size', '40 · small 28', '—'], ['Shape', 'circle', '50%'], ['Ring', '2px surface-card, so it sits on any background', '--sys-surface-card'], ['Fallback', 'initials, label 500', '--fs-label']],
  },
  {
    id: 'switch', name: 'Switch', group: 'Components', summary: 'Turns one setting on or off, with an instant effect: the light / dark switch.',
    overview: <Stage label="Click to toggle"><div className="dsp-row"><Switch /><span className="ds-body-md">Dark mode</span></div></Stage>,
    specs: [['Track', '76 × 40, full corner', '--sys-radius-full'], ['Thumb', '32, card fill, level 1, sun or moon icon', '--sys-elevation-1'], ['On', 'accent track', '--sys-accent'], ['Motion', '250ms standard', '--sys-duration-medium'], ['Role', 'switch', 'aria-checked']],
  },
  {
    id: 'card', name: 'Card', group: 'Components', summary: 'Holds one subject. Elevated on the page, filled inside another card, outlined for references.',
    overview: <Stage label="Elevated · filled · outlined"><div className="dsp-grid-3">
      <div className="ds-card"><span className="ds-label">Saved each month</span><p className="dsp-big">3<span className="ds-body-md"> days</span></p></div>
      <div className="ds-card is-filled"><h3 className="ds-title-md">Look first</h3><p className="ds-body-md">Agents propose; a person approves before anything is sent.</p></div>
      <div className="ds-card is-outlined"><h3 className="ds-title-md">Material 3</h3><p className="ds-body-md">Role names and state layers.</p></div>
    </div></Stage>,
    specs: [['Elevated', 'surface-card, level 1, corner xl 18, padding 24 · 20 · 16', '--sys-radius-xl'], ['Filled', 'surface-tile, no shadow, corner lg 14, padding 16', '--sys-radius-lg'], ['Outlined', '1px border-strong, corner lg 14, padding 16', '--sys-border-strong'], ['Content gap', '12', '--sys-space-3'], ['Title', 'title-md', '--fs-title-md'], ['Text', 'body-md', '--fs-body-md']],
    dos: ['One big number with a grey unit; label above the value.'],
    donts: ['Nest an elevated card in an elevated card; the inner one is filled.'],
  },
  {
    id: 'card-group', name: 'Card group', group: 'Components', summary: 'A row or grid of separate cards held in one grey panel, as in Keel’s “At a glance”. Used in case studies wherever cards would otherwise sit loose.',
    overview: <Stage label="Panel · outlined cards"><Vx fam="results"><div className="a-group" style={{ display: 'grid', gridTemplateColumns: 'repeat(3, minmax(0, 1fr))', '--card': '#F5F5F2', '--raised': '#fff' } as CSSProperties}>
      {([['mobile', 'Screens in the prototype', '6'], ['checklist', 'Steps to verify once', '9'], ['shield', 'Design risks, each with a guard', '4']] as const).map(([i, k, v]) => <div className="a-card" key={k} style={{ display: 'flex', flexDirection: 'column', gap: 8 }}><span className="a-chip sm"><Ico n={i} /></span><span className="a-label">{k}</span><span className="a-big">{v}</span></div>)}
    </div></Vx></Stage>,
    specs: [['Panel', 'surface #F5F5F2, corner 18, padding 20 (16 on phones), gap 8', '.a-group'], ['Card', 'page fill (white; raised grey in dark), 1px line ring, corner 12, padding 20 (16 on phones)', '.a-group > .a-card'], ['Order inside a card', 'icon tile, grey label, then the big number or content', '—']],
    dos: ['Put .a-group on the grid itself; the family keeps its own columns, content and motion.', 'Phones: full-width panel, 16px padding on all sides.'],
    donts: ['Give inner cards the panel’s own grey: they merge into one block.', 'Wrap a single card, or a group already inside a nest panel.'],
  },
  {
    id: 'tooltip', name: 'Tooltip', group: 'Components', summary: 'A short hint on hover or focus. Never holds a button or link.',
    overview: <Stage label="Plain tooltip"><span className="ds-tooltip">Copy link</span></Stage>,
    specs: [['Height', '28', '—'], ['Fill', 'text-primary / surface-card (inverted)', '—'], ['Label', 'label, 500', '--fs-label'], ['Shadow', 'level 2', '--sys-elevation-2']],
  },
]

const GROUPS = ['Start', 'Foundations', 'Components'] as const
const TAB_NAMES = ['overview', 'specs', 'guidelines'] as const

function parse() {
  const [, , page = 'overview', tab = 'overview'] = location.hash.split('/')
  return { page: DOCS.some((d) => d.id === page) ? page : 'overview', tab: (TAB_NAMES as readonly string[]).includes(tab) ? tab : 'overview' }
}

export default function DesignSystemPage() {
  const { theme, toggleTheme } = useTheme()
  const [{ page, tab }, setRoute] = useState(parse)
  useEffect(() => {
    const f = () => { setRoute(parse()); document.querySelector('.dsp-main')?.scrollTo(0, 0); window.scrollTo(0, 0) }
    addEventListener('hashchange', f); return () => removeEventListener('hashchange', f)
  }, [])
  useEffect(() => { document.title = `${doc.name} · Design system` })
  const doc = DOCS.find((d) => d.id === page)!
  const tabs = TAB_NAMES.filter((t) => t === 'overview' || (t === 'specs' ? doc.specs : doc.dos || doc.donts))
  const shown = tabs.includes(tab as typeof tabs[number]) ? tab : 'overview'
  const i = DOCS.indexOf(doc), next = DOCS[i + 1]

  return (
    <div className="dsp">
      <nav className="dsp-rail" aria-label="Design system">
        <a className="dsp-brand ds-title-md" href="#/">← Portfolio</a>
        {GROUPS.map((g) => (
          <div key={g} className="dsp-group">
            <p className="ds-label">{g}</p>
            {DOCS.filter((d) => d.group === g).map((d) => <a key={d.id} href={`#/design-system/${d.id}`} aria-current={d.id === page ? 'page' : undefined}>{d.name}</a>)}
          </div>
        ))}
        <div className="dsp-theme"><button className="ds-switch" role="switch" aria-checked={theme === 'dark'} aria-label="Dark mode" onClick={toggleTheme} /><span className="ds-body-md">Dark</span></div>
      </nav>
      <main className="dsp-main" id="main">
        <header className="dsp-head">
          <p className="ds-label">{doc.group}</p>
          <h1 className="ds-display">{doc.name}</h1>
          <p className="ds-body-lg dsp-lead">{doc.summary}</p>
          {tabs.length > 1 ? <div className="ds-glass-tabs" role="tablist">{tabs.map((t) => <a key={t} role="tab" aria-selected={shown === t} href={`#/design-system/${doc.id}/${t}`}>{t[0].toUpperCase() + t.slice(1)}</a>)}</div> : null}
        </header>
        {shown === 'overview' ? <>{doc.overview}{doc.replaces ? <aside className="dsp-replaces"><span className="ds-badge is-warning">Replaces</span><p className="ds-body-md">{doc.replaces}</p></aside> : null}</> : null}
        {shown === 'specs' && doc.specs ? <section className="dsp-section"><table className="dsp-table"><thead><tr><th>Part</th><th>Value</th><th>Token</th></tr></thead><tbody>{doc.specs.map(([a, b, c]) => <tr key={a}><td className="ds-title-md">{a}</td><td className="ds-body-md">{b}</td><td>{c === '—' ? <span className="ds-label">—</span> : <code>{c}</code>}</td></tr>)}</tbody></table></section> : null}
        {shown === 'guidelines' ? <section className="dsp-section dsp-dodont">
          {doc.dos ? <div className="ds-card is-outlined"><span className="ds-badge is-success">Do</span><ul>{doc.dos.map((x) => <li key={x} className="ds-body-md">{x}</li>)}</ul></div> : null}
          {doc.donts ? <div className="ds-card is-outlined"><span className="ds-badge is-danger">Don’t</span><ul>{doc.donts.map((x) => <li key={x} className="ds-body-md">{x}</li>)}</ul></div> : null}
        </section> : null}
        {next ? <a className="dsp-next" href={`#/design-system/${next.id}`}><span className="ds-label">Up next</span><span className="ds-title-lg">{next.name} <Arrow /></span></a> : null}
      </main>
    </div>
  )
}
