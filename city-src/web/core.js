// Pure helpers (no DOM): projection world metres <-> render pixels, walkable test, saved progress.
// Used by app.js and test.html; also runs in node for the self-test.
(function (root) {
  const C = root.CITY_CONFIG;
  const R2 = Math.SQRT2, EL = C.camera.elevation * Math.PI / 180, SE = Math.sin(EL), CE = Math.cos(EL);
  const W = C.image.w, H = C.image.h, S = W / C.camera.orthoWidth;   // px per metre
  const [tx, ty, tz] = C.camera.target;
  const U0 = (tx + ty) / R2, V0 = (ty - tx) / R2 * SE + tz * CE;

  // Orthographic camera at azimuth -45: screen u = (x+y)/sqrt2, screen v = (y-x)/sqrt2 * sin(el) + z cos(el)
  function project(x, y, z = 0) {
    const u = (x + y) / R2, v = (y - x) / R2 * SE + z * CE;
    return [W / 2 + (u - U0) * S, H / 2 - (v - V0) * S];
  }
  function unproject(px, py) {   // onto the ground plane z = 0
    const u = (px - W / 2) / S + U0, vg = (V0 - (py - H / 2) / S) / SE;
    return [(u - vg) / R2, (u + vg) / R2];
  }
  const pinPx = p => p.pinPx || project(p.xy[0], p.xy[1], C.pinZ);
  const door = p => p.door || [p.xy[0], p.xy[1] - 7];   // pavement in front of the plot (every place faces south)

  function walkable(x, y) {
    const [px, py] = project(x, y);
    if (px < 10 || py < 10 || px > W - 10 || py > H - 10) return false;
    const [a, b, c, d] = C.pier;
    if (x >= a && x <= c && y >= b && y <= d) return true;
    return y <= C.seaY;
  }

  const blank = () => ({ stamps: {}, tasks: {}, welcomed: false, sound: null, completeSeen: false });
  function makeStore(key, storage) {
    return {
      load() {
        try { return Object.assign(blank(), JSON.parse(storage.getItem(key)) || {}); } catch (e) { return blank(); }
      },
      save(st) { try { storage.setItem(key, JSON.stringify(st)); } catch (e) { /* private mode: progress lives for this visit only */ } },
    };
  }
  const built = () => C.places.filter(p => p.built);
  function progress(st) {
    const total = built().length + C.tasks.length;
    const done = built().filter(p => st.stamps[p.id]).length + C.tasks.filter(t => st.tasks[t.id]).length;
    return { done, total, complete: done === total };
  }

  root.CityCore = { project, unproject, pinPx, door, walkable, makeStore, progress, built, S, W, H };
})(typeof window !== 'undefined' ? window : globalThis);
