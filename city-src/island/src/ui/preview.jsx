// Dev preview: every overlay screen over a plain sky gradient. ?s=<screen> or window.__ui.getState().set(...) from refshot.
import { createRoot } from 'react-dom/client';
import UI from './UI';
import { ui } from './store';
// ?skin=a..e: HUD look choices (skins/skin-x.css), loaded after ui.css
const SKIN = new URLSearchParams(location.search).get('skin');
if (/^[a-e]$/.test(SKIN)) import(`./skins/skin-${SKIN}.css`);
// ?layout=1..5: HUD layout choices (layouts/layout-N.css)
const LAYOUT = new URLSearchParams(location.search).get('layout');
// ?nav=, ?chip=, ?menu= ..: mix and match per slot (ui/mix, mixer.html)
import './mix/load.js';
if (LAYOUT && /^[1-5]$/.test(LAYOUT)) import(`./layouts/layout-${LAYOUT}.css`);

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
  // one hidden button per screen: the Figma reader (figma-type-plugin, islands-hud) clicks them in SCREENS order
  document.body.insertAdjacentHTML('beforeend', '<div hidden>' + Object.keys(SCREENS).map(k => `<button class="pv-view" onclick="__show('${k}')">${k}</button>`).join('') + '</div>');
  createRoot(document.getElementById('root')).render(<div style={{ height: '100vh', background: 'linear-gradient(#f4e6d6, #cddcda)' }}><UI /></div>);
});
