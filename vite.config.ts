import react from '@vitejs/plugin-react'
import { defineConfig } from 'vite'

/** The loading screen's words and the page description follow the portfolio's domain (src/portfolio.ts). */
const domainHtml: Record<string, { loader: string[]; description: string }> = {
  relex: {
    loader: ['I turn planning data', 'into decisions', 'planners trust'],
    description: 'Abhishek Kashid, a RELEX Forecasting & Replenishment consultant.',
  },
  'power-apps': {
    loader: ['I turn Excel and email', 'into AI-powered', 'apps and agents'],
    description: 'Abhishek Kashid, a Power Platform and Copilot Studio developer.',
  },
  'relex-power-apps': {
    loader: ['I build apps and agents', 'for planners', 'who run on RELEX'],
    description: 'Abhishek Kashid, a Power Platform developer with RELEX Forecasting & Replenishment experience.',
  },
}

const domainPage = {
  name: 'domain-page',
  transformIndexHtml(html: string) {
    const page = domainHtml[process.env.VITE_PORTFOLIO ?? '']
    if (!page) return html
    return html
      .replace(/(<p class="page-loader-text">)[\s\S]*?(<\/p>)/, `$1${page.loader.map((line) => `<span>${line}</span>`).join('')}$2`)
      .replace(/(<meta\s+name="description"\s+content=")[^"]*/, `$1${page.description}`)
  },
}

// https://vite.dev/config/
export default defineConfig({
  plugins: [react(), domainPage],
})
