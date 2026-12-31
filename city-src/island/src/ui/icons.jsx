// Line icons (24 grid, 1.8 stroke, currentColor). No emoji anywhere.
const P = {
  soundOn: 'M4 9.5h3l4.5-4v13L7 14.5H4zM15.5 9a4 4 0 010 6M18 6.5a7.5 7.5 0 010 11',
  soundOff: 'M4 9.5h3l4.5-4v13L7 14.5H4zM16 9.5l5 5M21 9.5l-5 5',
  plus: 'M12 5v14M5 12h14', minus: 'M5 12h14',
  expand: 'M4 9V4h5M20 9V4h-5M4 15v5h5M20 15v5h-5',
  target: 'M12 5a7 7 0 100 14 7 7 0 000-14zM12 10a2 2 0 100 4 2 2 0 000-4zM12 2.5v3M12 18.5v3M2.5 12h3M18.5 12h3',
  close: 'M6 6l12 12M18 6L6 18', left: 'M14.5 6l-6 6 6 6', right: 'M9.5 6l6 6-6 6', down: 'M6 9.5l6 6 6-6',
  arrow: 'M7 17L17 7M9 7h8v8',
  cube: 'M12 3l8 4.5v9L12 21l-8-4.5v-9zM4 7.5l8 4.5 8-4.5M12 12v9', check: 'M6.5 12.2l3.6 3.6 7.4-7.6',
  help: 'M12 3.5a8.5 8.5 0 100 17 8.5 8.5 0 000-17zM9.6 9.4a2.5 2.5 0 014.8.9c0 1.7-2.4 2-2.4 3.6M12 16.6v.2',
  stamp: 'M12 3.5a8.5 8.5 0 100 17 8.5 8.5 0 000-17zM8.5 12.2l2.3 2.3 4.7-4.9',
  passport: 'M6.5 3.5h10a1.5 1.5 0 011.5 1.5v14a1.5 1.5 0 01-1.5 1.5h-10A1.5 1.5 0 015 19V5a1.5 1.5 0 011.5-1.5zM11.5 8a3 3 0 100 6 3 3 0 000-6zM9 17h5',
  scooter: 'M6 18.5a2 2 0 100-4 2 2 0 000 4zM18 18.5a2 2 0 100-4 2 2 0 000 4zM8 16.5h7l2-8h2.5M15 8.5h-2',
  jump: 'M12 18V6M7 10.5l5-5 5 5M6 20.5h12',
  paw: 'M7 8.5a1.6 1.6 0 100 3.2 1.6 1.6 0 000-3.2zM11 5a1.6 1.6 0 100 3.2A1.6 1.6 0 0011 5zM15.5 6a1.6 1.6 0 100 3.2 1.6 1.6 0 000-3.2zM18 10a1.6 1.6 0 100 3.2 1.6 1.6 0 000-3.2zM8.5 17.5c0-3 2-5 4.5-5s4 2 4 4-1.5 3-3 3c-1 0-1.5-.5-2.5-.5s-1.5.5-2 .5c-.6 0-1-.9-1-2z',
  bench: 'M4 10h16M5 14h14M7 14v5M17 14v5M6 10V7M18 10V7',
  door: 'M6 20.5V4.5h9v16M4 20.5h16M12.5 12.5h.01',
  layout: 'M4.5 5h15v14h-15zM4.5 9.5h15M9.5 9.5V19',
  layers: 'M12 4l8 4-8 4-8-4zM4 12l8 4 8-4M4 16l8 4 8-4',
  cursor: 'M8 4.5v11l3-2.5 2 5 2-1-2-5h4z',
  mail: 'M4 6.5h16v11H4zM4.5 7l7.5 6 7.5-6',
  pin: 'M12 21s6-5.7 6-11a6 6 0 10-12 0c0 5.3 6 11 6 11zM12 8a2 2 0 100 4 2 2 0 000-4z',
};
export const ACT_ICON = { pet: 'paw', sit: 'bench', open: 'door', read: 'mail' };
export const WORK_ICON = ['layout', 'cursor', 'layers', 'target'];
export function Ico({ k, size = 20 }) {
  return <svg className="u-ico" width={size} height={size} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true"><path d={P[k] || ''} /></svg>;
}
