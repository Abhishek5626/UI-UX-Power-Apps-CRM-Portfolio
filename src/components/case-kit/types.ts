/** Shape of src/pages/case-data/<project>.json, written by figma-board/case_data.py. */
export type Ref = { id: string; app: string; group: string; take: string; w: number; h: number; usedIn: { screen: string; n: number; part: string }[] }
export type Box = { n: number; x: number; y: number; w: number; h: number; label: string; short: string; ref: string; crop: { l: number; t: number; w: number; h: number }; fin: { x: number; y: number; w: number; h: number } }
export type Screen = { key: string; label: string; frame: number[]; boxes: Box[]; design: string; notes: { n: number; text: string; what: string; from: string; why: string }[] }
export type Tokens = {
  name: string
  colors: { group: string; items: { name: string; var: string; hex: string; use: string }[] }[]
  fonts?: { display: string; body: string }
  type: { name: string; size: number; weight: number; lh: number; sample: string; font?: string }[]
  space: number[]
  radius: { name: string; px: number }[]
}
export type CaseData = { screens: Screen[]; refs: Ref[]; tokens: Tokens; copy?: import('./LiveSystem.tsx').Copy }
