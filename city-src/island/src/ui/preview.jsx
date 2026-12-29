// Dev preview: every overlay screen over a plain sky gradient. ?s=<screen> or window.__ui.getState().set(...) from refshot.
import { createRoot } from 'react-dom/client';
import UI from './UI';
import { ui } from './store';

const W = window;
W.__ui = ui;
const SCREENS = {
  loading: { phase: 'loading', loaded: 2, total: 4 },
  welcome: { phase: 'welcome', heroXY: [620, 400] },
  play: { phase: 'play' },
  menu: { phase: 'play', sheet: 'menu' },
  work: { phase: 'play', sheet: 'work' },
  prox: { phase: 'play', prox: { id: 'my-studio', verb: 'Open My Studio' }, heroXY: [720, 380] },
  pet: { phase: 'play', prox: { id: 'dog', verb: 'Pet the dog' }, heroXY: [720, 380] },
  toast: { phase: 'play', toastMsg: "That's the sea. Bridges link the islands." },
  postcard: { phase: 'play', card: { id: 'travel', title: 'Marine Drive at night', where: 'Mumbai', lines: ['Where I go to think when a design will not come together.'] } },
  panel: { phase: 'play', panel: 'my-work', workIndex: 1 },
  passport: { phase: 'play', sheet: 'passport', stamps: { 'work-0': 1, 'my-studio': 1, travel: 1 } },
  complete: { phase: 'play', sheet: 'complete' },
};
W.__show = k => { localStorage.removeItem('island.ui.v1'); ui.setState({ sheet: null, panel: null, prox: null, heroXY: null, toastMsg: '', card: null, stamps: {}, ...SCREENS[k] }); };
fetch('/src/content/site-content.json').then(r => r.json()).then(content => {
  ui.setState({ content });
  W.__show(new URLSearchParams(location.search).get('s') || 'welcome');
  createRoot(document.getElementById('root')).render(<UI />);
});
