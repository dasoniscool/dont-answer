// What a hand, a face or a whole body can use: corners to look round, openings to go through, gaps to squeeze into, holes to reach through.
export function anchors(P) {
  const corners = [], openings = [], seen = new Set();
  for (const f of P.walls) for (const [e, t, dir] of [[f.e0, f.t0, -1], [f.e1, f.t1, 1]]) if (e && e[1] - e[0] > .4) { const x = f.alongZ ? f.line : t, z = f.alongZ ? t : f.line, k = `${x},${z},${f.n}`; if (seen.has(k)) continue; seen.add(k); corners.push({ x, z, y0: e[0], y1: e[1], face: f.n, past: f.alongZ ? [0, 0, dir] : [dir, 0, 0], space: f.A.id }); }
  // an opening: a carved box thinner than it is wide (or marked), with air on two opposite sides
  for (const s of P.spaces) { if (s.solid || s.hole === false) continue; const w = s.x1 - s.x0, d = s.z1 - s.z0, cx = (s.x0 + s.x1) / 2, cz = (s.z0 + s.z1) / 2; if (P.at(cx, cz) !== s) continue; for (const [ax, thick, wide, a, b] of [['x', w, d, P.at(s.x0 - .02, cz), P.at(s.x1 + .02, cz)], ['z', d, w, P.at(cx, s.z0 - .02), P.at(cx, s.z1 + .02)]]) { const wall = ax === 'x' ? !P.at(cx, s.z0 - .02) && !P.at(cx, s.z1 + .02) : !P.at(s.x0 - .02, cz) && !P.at(s.x1 + .02, cz); if (!a || !b || !wall) continue; const high = s.y1 - s.y0, sill = s.y0 - Math.max(a.y0, b.y0), kind = sill > .4 ? 'hole' : wide < .62 ? 'squeeze' : high < 1.3 ? 'crawl' : high < 2.3 && thick < .6 ? 'door' : thick < .6 ? 'arch' : null; if (kind) openings.push({ kind, axis: ax, x: cx, z: cz, wide, high, thick, y0: s.y0, from: a.id, to: b.id, space: s.id }); } }
  return { corners, openings };
}
