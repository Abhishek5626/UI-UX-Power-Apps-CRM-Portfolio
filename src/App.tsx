import { lazy, Suspense, useEffect, useState } from 'react'
import { HomePage } from './pages/HomePage.tsx'
import { PerfPanel } from './components/PerfPanel.tsx'
import { ThemeProvider } from './theme.tsx'
import { SiteSwitch, ViewToggle } from './components/ViewLinks.tsx'

const showPerfPanel = new URLSearchParams(location.search).has('perf')
// Own chunk: the reference page adds nothing to the portfolio's first load.
const DesignSystemPage = lazy(() => import('./design-system/DesignSystemPage.tsx'))
const isDesignSystem = () => location.hash.startsWith('#/design-system')
// Not linked anywhere yet: the entry point is decided later.
const StudioPage = lazy(() => import('./studio/StudioPage.tsx'))
const isStudio = () => location.hash.startsWith('#/studio')

export default function App() {
  const [ds, setDs] = useState(isDesignSystem)
  const [studio, setStudio] = useState(isStudio)
  useEffect(() => {
    const f = () => { setDs(isDesignSystem()); setStudio(isStudio()) }
    addEventListener('hashchange', f)
    return () => removeEventListener('hashchange', f)
  }, [])
  return (
    <ThemeProvider>
      {studio ? <Suspense fallback={null}><StudioPage /><ViewToggle /><SiteSwitch studio /></Suspense> : ds ? <Suspense fallback={null}><DesignSystemPage /></Suspense> : <HomePage />}
      {showPerfPanel ? <PerfPanel /> : null}
    </ThemeProvider>
  )
}
