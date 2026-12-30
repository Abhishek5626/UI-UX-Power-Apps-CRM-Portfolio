(() => { const S = window.__hisScene || (window.__rt && window.__rt.scene); if (!S) return 'noscene'; S.updateMatrixWorld(true); const o = {};
S.traverse(m => { if (!m.isMesh) return; const e = m.matrixWorld.elements; let p = [e[12], e[13], e[14]];
  if (m.isInstancedMesh) { const a = m.instanceMatrix.array; let s = 0; for (let k = 0; k < Math.min(m.count, 400); k++) s += Math.abs(a[k*16+12]) + Math.abs(a[k*16+13]) + Math.abs(a[k*16+14]) + Math.abs(a[k*16]); p.push(+s.toFixed(3)); }
  if (m.isSkinnedMesh && m.skeleton) { const b = m.skeleton.bones; let s = 0; for (const x of b.slice(0, 30)) s += Math.abs(x.quaternion.x) + Math.abs(x.quaternion.y) + Math.abs(x.position.y); p.push(+s.toFixed(4)); }
  o[m.uuid] = p.map(v => +(+v).toFixed(3)); });
return { snap: o, clips: (window.__clips || []).map(c => [c.name, +(c.duration||0).toFixed(2), (c.tracks||[]).length, (c.tracks||[]).slice(0,3).map(t => t.name).join(',')]) }; })()
