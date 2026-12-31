import { useCallback, useEffect, useRef, useState } from 'react'

const allProjects = [
  'case-study-1',
  'case-study-2',
  'case-study-3',
  'case-study-4',
  'case-study-5',
  'case-study-6',
  'case-study-7',
  'case-study-8',
  'case-study-9',
  'case-study-10',
  'case-study-11',
  'case-study-12',
  'case-study-13',
  'case-study-14',
  'case-study-15',
  'case-study-16',
  'case-study-17',
  'case-study-18',
  'case-study-19',
  'case-study-20',
  'case-study-21',
  'case-study-22',
  'case-study-23',
  'case-study-26',
  'case-study-25',
] as const

export type ProjectId = (typeof allProjects)[number]

/** Archived 17 Dec (PAUx Academy, PAUX LMS): the code stays, but no link, arrow or URL opens them. */
const archived: readonly ProjectId[] = ['case-study-1', 'case-study-2']
export const projectOrder = allProjects.filter((id) => !archived.includes(id))

export const projectTitles: Record<ProjectId, string> = {
  'case-study-1': 'PAUx Academy',
  'case-study-2': 'Developing the PAUX LMS',
  'case-study-3': 'QA Platform For a Trillion Dollar Company',
  'case-study-4': 'Agentic AI',
  'case-study-5': 'Quik assistant',
  'case-study-6': 'AI Project Management App',
  'case-study-7': 'RELEX F&R Rollout for a Fresh Grocery Retailer',
  'case-study-8': 'AI Module for RELEX',
  'case-study-9': 'Exception-Based Planning: Alerts and Auto-Ordering',
  'case-study-10': 'Complex Power App Solution',
  'case-study-11': 'Damage Claim App with AI Intake',
  'case-study-12': 'MCP-Powered Copilot Agent',
  'case-study-13': 'Power Automate and ERP Integration',
  'case-study-14': 'Fresh Waste Root Cause: Promotion Flagging',
  'case-study-15': 'SKU Recode: Sales History Migration',
  'case-study-16': 'New-Office Supply Rollout',
  'case-study-17': 'Hypercare: The Tickets I Solved',
  'case-study-18': 'Agent Control Room',
  'case-study-19': 'Clinic Copilot',
  'case-study-20': 'Keel',
  'case-study-21': 'Lilt',
  'case-study-22': 'Veer',
  'case-study-23': 'Upskill',
  'case-study-26': 'Wealth platform',
  'case-study-25': 'DataBraid',
}

type DrawerHistoryState = {
  projectDrawer: ProjectId | null
  pushedByDrawer?: boolean
  depth?: number
}

function isProjectId(value: string): value is ProjectId {
  return (projectOrder as readonly string[]).includes(value)
}

function landingPath() {
  const path = window.location.pathname.replace(/\/+$/, '') || '/'
  const slug = path.replace(/^\//, '')
  return isProjectId(slug) ? '/' : path
}

function cleanUrl() {
  return `${landingPath()}${window.location.search}`
}

function hashUrl(id: ProjectId) {
  return `${cleanUrl()}#/${id}`
}

export function projectFromHash(hash: string): ProjectId | null {
  const slug = hash.replace(/^#/, '').replace(/^\//, '')
  return isProjectId(slug) ? slug : null
}

export function projectFromLocation(): ProjectId | null {
  const fromHash = projectFromHash(window.location.hash)
  if (fromHash) return fromHash
  const path = window.location.pathname.replace(/^\/+|\/+$/g, '')
  return isProjectId(path) ? path : null
}

function historyState(): DrawerHistoryState | null {
  const state = window.history.state as DrawerHistoryState | null
  return state && typeof state === 'object' ? state : null
}

/**
 * The open project lives in the URL hash. Opening pushes one history entry on
 * top of the landing page. Moving between projects replaces that entry, so
 * Back and Close both return to the landing page. Forward restores the project
 * that was open.
 */
export function useProjectDrawer() {
  const [projectId, setProjectId] = useState<ProjectId | null>(projectFromLocation)
  const closingRef = useRef(false)

  useEffect(() => {
    const sync = () => {
      closingRef.current = false
      setProjectId(projectFromLocation())
    }

    window.addEventListener('popstate', sync)
    window.addEventListener('hashchange', sync)

    const initial = projectFromLocation()
    if (initial && !historyState()?.pushedByDrawer) {
      window.history.replaceState({ projectDrawer: null }, '', cleanUrl())
      window.history.pushState(
        { projectDrawer: initial, pushedByDrawer: true, depth: 1 },
        '',
        hashUrl(initial),
      )
      setProjectId(initial)
    }

    return () => {
      window.removeEventListener('popstate', sync)
      window.removeEventListener('hashchange', sync)
    }
  }, [])

  const open = useCallback((id: ProjectId) => {
    const state = historyState()
    if (projectFromLocation() === id && state?.pushedByDrawer) {
      setProjectId(id)
      return
    }

    if (state?.pushedByDrawer) {
      window.history.replaceState(
        {
          projectDrawer: id,
          pushedByDrawer: true,
          depth: state.depth ?? 1,
        },
        '',
        hashUrl(id),
      )
      setProjectId(id)
      return
    }

    window.history.pushState(
      { projectDrawer: id, pushedByDrawer: true, depth: 1 },
      '',
      hashUrl(id),
    )
    setProjectId(id)
  }, [])

  const close = useCallback(() => {
    if (closingRef.current) return
    const state = historyState()
    const depth = state?.pushedByDrawer ? (state.depth ?? 1) : 0
    if (depth > 0) {
      closingRef.current = true
      window.history.go(-depth)
      return
    }

    window.history.replaceState({ projectDrawer: null }, '', cleanUrl())
    setProjectId(null)
  }, [])

  return { projectId, open, close }
}
