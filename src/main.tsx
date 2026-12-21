import { lazy, StrictMode, Suspense } from 'react'
import { createRoot } from 'react-dom/client'
import App from './App.tsx'
import './index.css'
import './components/glass-control.css'
import './components/card-surface.css'
import './portfolio-v10.css' // round-12 keeps (taste board), light mode
import './design-system/design-system.css'
import './design-system/adopt.css' // site controls on the design-system specs
import { startCardNudge } from './components/cardNudge.ts'
import { startVideoUnlock } from './components/videoUnlock.ts'
import { portfolio } from './portfolio.ts'

document.title = portfolio.title

// Dev only: ?taste=vNN&round=NN loads a token override from the taste-round server, to vote on type/spacing versions.
if (import.meta.env.DEV) {
  const q = new URLSearchParams(window.location.search)
  const v = q.get('taste')
  const r = q.get('round') ?? '06'
  if (v && /^v\d{2}$/.test(v) && /^\d{2}$/.test(r)) {
    const link = document.createElement('link')
    link.rel = 'stylesheet'
    link.href = `http://localhost:5196/rounds/round-${r}/${v}.css`
    document.head.append(link)
  }
  // ?skin=<id> loads public/skins/<id>.css, one version on the round-12 marking board.
  const skin = q.get('skin')
  if (skin && /^[a-z0-9-]+$/.test(skin)) {
    const link = document.createElement('link')
    link.rel = 'stylesheet'
    link.href = `/skins/${skin}.css`
    document.head.append(link)
  }
}

const rootElement = document.getElementById('root')

if (!rootElement) {
  throw new Error('Root element #root was not found.')
}

// Built pages load the main stylesheet without blocking (vite.config.ts): render once it has applied, so nothing shows unstyled.
const appCss = document.querySelector<HTMLLinkElement>('#app-css')
const cssReady = new Promise<void>((resolve) => {
  if (!appCss || appCss.sheet) return resolve()
  // The first load event is the preload finishing; the sheet exists once the swapped-in stylesheet applies.
  appCss.addEventListener('load', () => appCss.sheet && resolve())
  appCss.addEventListener('error', () => resolve())
  setTimeout(resolve, 8000) // never leave the page blank
})

// Staging-only marking board for the intro's chrome (?metal-board); remove once a take is picked.
const MetalBoard = lazy(() => import('./components/mascot/MetalBoard.tsx'))
const metalBoard = new URLSearchParams(window.location.search).has('metal-board')
// Staging-only marking board for the guide's gradient skin (?mascot-board); remove once a take is picked.
const MascotBoard = lazy(() => import('./components/mascot/MascotBoard.tsx'))
const mascotBoard = new URLSearchParams(window.location.search).has('mascot-board')

cssReady.then(() =>
  createRoot(rootElement).render(
    <StrictMode>
      {mascotBoard ? (
        <Suspense fallback={null}>
          <MascotBoard />
        </Suspense>
      ) : metalBoard ? (
        <Suspense fallback={null}>
          <MetalBoard />
        </Suspense>
      ) : (
        <App />
      )}
    </StrictMode>,
  ),
)

startCardNudge()

startVideoUnlock()
// Chrome rings on primary buttons: its own chunk with the shader, loaded once the page has settled (Safari has no requestIdleCallback).
const startMetal = () => void import('./components/metal/metalButtons.tsx').then((m) => m.startMetalButtons())
window.addEventListener('load', () => (typeof window.requestIdleCallback === 'function' ? requestIdleCallback(startMetal, { timeout: 3000 }) : setTimeout(startMetal, 1500)), { once: true })
