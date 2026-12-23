import react from '@vitejs/plugin-react'
import { defineConfig } from 'vite'

/** The page description follows the portfolio's domain (src/portfolio.ts). */
const domainHtml: Record<string, { description: string }> = {
  relex: {
    description: 'Abhishek Kashid, a RELEX Forecasting & Replenishment consultant.',
  },
  'power-apps': {
    description: 'Abhishek Kashid, a Power Platform and Copilot Studio developer.',
  },
  'relex-power-apps': {
    description: 'Abhishek Kashid, a Power Platform developer with RELEX Forecasting & Replenishment experience.',
  },
}

const domainPage = {
  name: 'domain-page',
  transformIndexHtml(html: string) {
    const page = domainHtml[process.env.VITE_PORTFOLIO ?? '']
    // Link-preview card for the UI/UX site only; scrapers need absolute URLs.
    if (!page) return html.replace('</title>', `</title>
    <meta property="og:type" content="website" />
    <meta property="og:url" content="https://abhishek-portfolio-ui-ux.vercel.app/" />
    <meta property="og:title" content="Abhishek Kashid | Product Designer" />
    <meta property="og:description" content="Senior UI/UX and product designer. Portfolio and case studies." />
    <meta property="og:image" content="https://abhishek-portfolio-ui-ux.vercel.app/og-ui-ux.jpg" />
    <meta property="og:image:width" content="1200" />
    <meta property="og:image:height" content="627" />
    <meta name="twitter:card" content="summary_large_image" />
    <meta name="twitter:image" content="https://abhishek-portfolio-ui-ux.vercel.app/og-ui-ux.jpg" />`)
    return html.replace(/(<meta\s+name="description"\s+content=")[^"]*/, `$1${page.description}`)
  },
}

/**
 * The main stylesheet must not hold back the intro screen (index.html styles it inline): load it as a
 * preload that turns itself into a stylesheet. main.tsx waits for it to apply before rendering the app.
 */
const nonBlockingCss = {
  name: 'non-blocking-css',
  apply: 'build' as const,
  transformIndexHtml: {
    order: 'post' as const,
    handler: (html: string) =>
      html.replace(
        /<link rel="stylesheet" crossorigin href="(\/assets\/index-[^"]+\.css)">/,
        `<link id="app-css" rel="preload" as="style" crossorigin href="$1" onload="this.onload=null;this.rel='stylesheet'">
    <noscript><link rel="stylesheet" crossorigin href="$1"></noscript>`,
      ),
  },
}

// https://vite.dev/config/
export default defineConfig({
  // No live reload: the phone preview runs through a tunnel, and every file save was refreshing the page under the user's thumb. Reload by hand to see a change.
  server: { hmr: false },
  plugins: [react(), domainPage, nonBlockingCss],
})
