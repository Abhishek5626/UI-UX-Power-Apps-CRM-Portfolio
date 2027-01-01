import './footer-studio.css'

const LINKEDIN = 'https://www.linkedin.com/in/abhishekkkashidd/'
const INSTAGRAM = ''

/* The footer: left = badge + small caps lines, right = socials + copyright. */
export function FooterStudio() {
  const Mark = <><svg viewBox="0 0 64 64" aria-hidden="true"><circle cx="32" cy="32" r="29" fill="#8fc4f7" /><circle cx="33" cy="34" r="21.5" fill="#f4dcf8" /><ellipse cx="28" cy="33" rx="3.6" ry="5.2" fill="#1d1733" /><ellipse cx="42" cy="33" rx="3.6" ry="5.2" fill="#1d1733" /><path d="M30 43q5 4 10 0" fill="none" stroke="#1d1733" strokeWidth="2" strokeLinecap="round" /></svg>Abhishek Kashid</>
  return (
    <footer className="ft">
      <div className="fa">
        <div className="fa-left">
          <span className="fa-logo" data-glint-stop="">{Mark}</span>
          <div className="fa-lines">
            <p>Measured, routed and shipped</p>
            <p>by Abhishek Kashid at</p>
            <p><span className="fa-pill">Mumbai</span> with <span className="fa-pill">Claude Code</span></p>
            <p>from every session</p>
            <span className="fa-dots" aria-hidden="true">{Array.from({ length: 7 }, (_, i) => <i key={i} style={{ '--i': i } as Record<string, number>} />)}</span>
            <p>to every token</p>
          </div>
        </div>
        <div className="fa-right">
          <nav className="fa-soc" aria-label="Social links">
            <a href={LINKEDIN} target="_blank" rel="noreferrer" aria-label="LinkedIn"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7.5 10v7M7.5 6.9v.1M11.5 17v-4a2.5 2.5 0 0 1 5 0v4M11.5 10v7" /></svg></a>
            <a href="https://github.com/Abhishek5626" target="_blank" rel="noreferrer" aria-label="GitHub"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M9.5 18.5c-3.5 1-3.5-2-5-2.3M14.5 20v-3.2a2.6 2.6 0 0 0-.7-2c2.4-.3 4.9-1.200 4.9-5.300a4.100 4.100 0 0 0-1.100-2.900 3.800 3.800 0 0 0-.1-2.900s-.9-.3-3 1.100a10.300 10.300 0 0 0-5.400 0c-2.100-1.400-3-1.100-3-1.100a3.800 3.800 0 0 0-.1 2.900 4.100 4.100 0 0 0-1.100 2.900c0 4.100 2.500 5 4.900 5.300a2.600 2.600 0 0 0-.7 2V20" /></svg></a>
            {INSTAGRAM && <a href={INSTAGRAM} target="_blank" rel="noreferrer" aria-label="Instagram"><svg viewBox="0 0 24 24" aria-hidden="true"><rect x="5" y="5" width="14" height="14" rx="4" /><circle cx="12" cy="12" r="3.2" /><path d="M16.2 7.800v.1" /></svg></a>}
            <a href="/resume.pdf" aria-label="Resume"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M8 4.500h6l3.500 3.500v11.500h-9.500zM14 4.500v3.500h3.500M10.500 12.500h4.500M10.500 15.500h4.500" /></svg></a>
          </nav>
          <p className="fa-copy">© 2026 Abhishek’s Agency</p>
        </div>
      </div>
    </footer>
  )
}
