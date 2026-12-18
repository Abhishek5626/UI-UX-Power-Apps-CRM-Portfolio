import { lazy, Suspense, useEffect, useState } from 'react'
import { HomePage } from './pages/HomePage.tsx'
import { PerfPanel } from './components/PerfPanel.tsx'
import { ThemeProvider } from './theme.tsx'

const showPerfPanel = new URLSearchParams(location.search).has('perf')
// Own chunk: the reference page adds nothing to the portfolio's first load.
const DesignSystemPage = lazy(() => import('./design-system/DesignSystemPage.tsx'))
const isDesignSystem = () => location.hash.startsWith('#/design-system')

export default function App() {
  const [ds, setDs] = useState(isDesignSystem)
  useEffect(() => {
    const f = () => setDs(isDesignSystem())
    addEventListener('hashchange', f)
    return () => removeEventListener('hashchange', f)
  }, [])
  return (
    <ThemeProvider>
      {ds ? <Suspense fallback={null}><DesignSystemPage /></Suspense> : <HomePage />}
      {showPerfPanel ? <PerfPanel /> : null}
    </ThemeProvider>
  )
}
