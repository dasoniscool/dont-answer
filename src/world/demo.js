// The demo building: every kind of wall, corner, doorway and gap the creature will have to deal with, in one walkable loop.
import { Plan } from './plan.js';
export function demo() {
  const P = new Plan(), c = (...a) => P.carve(...a), S = (...a) => P.solid(...a), Y = 2.75, doors = [], lamps = [], gouges = [], fakes = [];
  const door = (x0, z0, x1, z1, o = {}) => { const s = c(x0, z0, x1, z1, o.y || 0, (o.y || 0) + (o.h || 2.1), o.wood === 'darkwood' ? 'doordark' : 'door', { casing: true, wood: o.wood || 'trim' }); if (o.leaf !== undefined) doors.push({ s, a: o.leaf, hinge: o.hinge || 0 }); return s; }, arch = (x0, z0, x1, z1, h, st = 'yellow') => c(x0, z0, x1, z1, 0, h, st, { arch: true });
  // yellow: where you wake up, the long corridor, the pillar hall
  c(0, 0, 5, 4, 0, Y, 'yellow', { name: 'start' }); c(-9, 4.2, 14, 5.9, 0, Y, 'yellow'); c(5.3, -7, 13.9, 4, 0, 3, 'yellow', { name: 'hall' });
  door(2, 4, 2.95, 4.2, { leaf: 1.15 }); arch(9, 4, 12, 4.2, 2.35); for (const [x, z] of [[8, -4], [11, -4], [8, -.6], [11, -.6]]) S(x, z, x + .5, z + .5); c(5.3, 1.7, 7.6, 1.86, 1.05, 3, 'yellow', { cap: 'trim' });
  P.slab(6.9, -5.2, .95, .08, .62, 0, 3, 'yellow'); P.slab(12.4, 1.5, .9, .08, -1.05, 0, 3, 'yellow'); c(10, -12, 11.2, -7, 0, 2.4, 'yellow'); c(5.2, -12, 10, -10.9, 0, 2.4, 'yellow');
  // inside the wall, behind the first room: 42 cm wide
  c(-4, -.64, 5.3, -.22, 0, 2.6, 'inside'); c(2.2, -.22, 2.66, 0, 1.02, 1.42, 'inside', { rough: true });
  // parlour
  c(-10, -5, -4, 3.95, 0, 3.15, 'parlour', { name: 'parlour' }); door(-5.9, 3.95, -4.95, 4.2, { leaf: -.5, wood: 'darkwood' }); S(-10, -1.2, -7.4, -1); 
  // the yellow maze
  c(-5.8, 6.1, 13.8, 20, 0, Y, 'yellow', { name: 'maze' }); c(-5.8, 17, 6, 20, 0, 2.05, 'yellow'); arch(0, 5.9, 1.7, 6.1, 2.35); c(10.2, 5.9, 10.62, 6.1, 0, 2.3, 'inside');
  for (const q of [[-2, 6.1, -1.8, 11], [-1.8, 10.8, 1.5, 11], [3.2, 8, 3.4, 14], [3.4, 8, 7.5, 8.2], [9.5, 6.1, 9.7, 12], [6, 11, 9.5, 11.2], [6, 14, 12.4, 14.2], [6, 14.2, 6.2, 17.6], [8, 15.6, 12.4, 15.8], [8, 16.22, 11, 17.4], [0, 13.6, .45, 14.05], [0, 17, .45, 17.45], [-3, 13.6, -2.55, 14.05], [-3, 17, -2.55, 17.45]]) S(...q);
  c(7, 11, 7.8, 11.2, 1.05, 1.62, 'yellow', { rough: true }); P.slab(-4, 8.6, 1.2, .08, .5, 0, Y, 'yellow'); P.slab(1.6, 15.6, .8, .08, -.35, 0, Y, 'yellow');
  // red hotel corridor, its rooms
  c(14.2, -7, 16, 22, 0, 2.65, 'hotel', { name: 'hotel' }); arch(14, 4.4, 14.2, 5.7, 2.3); c(13.9, -3, 14.2, -2.58, 0, 2.3, 'inside'); door(13.8, 16, 14.2, 16.95, { leaf: .3, wood: 'darkwood' });
  c(16.25, 0, 20, 4, 0, 2.6, 'green', { name: 'guest' }); door(16, 1.5, 16.25, 2.45, { leaf: .9, wood: 'darkwood' }); c(17.5, -.3, 18.4, 0, 0, .84, 'inside', { rough: true }); c(16.3, -5, 21, -.3, 0, 3.3, 'concrete', { name: 'hidden' }); door(16, -3.2, 16.3, -2.25, { leaf: .12, wood: 'darkwood' });
  // down the steps: wet concrete
  door(14.5, 22, 15.7, 22.25, { h: 2.2, wood: 'darkwood' }); for (let i = 0; i < 6; i++) c(14.5, 22.25 + i * .3, 15.7, 22.55 + i * .3, -.17 * (i + 1), 2.4 - .14 * i, 'concrete', { step: true }); c(2, 24.05, 20, 33, -1.02, 2.3, 'concrete', { name: 'cellar' });
  c(12.6, 28.2, 19.2, 32.2, -1.3, 2.3, 'concrete', { water: -1.17 }); for (const x of [6, 11, 16]) for (const z of [26.6, 30]) S(x, z, x + .6, z + .6);
  c(-6, 27.5, 2, 29, -1.02, 1.15, 'brick', { name: 'tunnel' }); for (let i = 0; i < 6; i++) c(-6.3 - i * .3, 27.5, -6 - i * .3, 29, -1.02 + .17 * (i + 1), 1.4 + .16 * i, 'brick', { step: true });
  // green rooms, joined by a passage whose ceiling keeps coming down
  c(-13, 25, -7.8, 31.5, 0, 2.9, 'green'); [[18, 19.6, 2.4], [19.6, 21, 2], [21, 22.3, 1.6], [22.3, 23.5, 1.2], [23.5, 25, .86]].forEach(([a, b, h]) => c(-9.6, a, -8.2, b, 0, h, 'green')); c(-12, 6.1, -6.2, 18, 0, 2.7, 'green', { name: 'green' }); arch(-8.6, 5.9, -7.4, 6.1, 2.3, 'green'); c(-6.2, 12, -5.8, 12.44, 0, 2.3, 'inside');
  S(-10, 9, -6.2, 9.2); S(-12, 12.5, -8.5, 12.7); P.slab(-9.6, 15.4, 1.3, .08, -.6, 0, 2.7, 'green');
  // washroom, with a hole down into the cellar
  c(1, 20.3, 7, 23.7, 0, 2.5, 'tile', { name: 'wash' }); door(3, 20, 3.95, 20.3, { h: 1.98, leaf: -.8 }); S(3, 22.2, 3.12, 23.7); S(5, 22.2, 5.12, 23.7); c(5.6, 23.7, 6.4, 24.05, 0, .84, 'inside', { rough: true });
  const lamp = (x, z, on, o = {}) => lamps.push(o.bulb ? { x, z, on, ...o } : { x: Math.round(x / .6) * .6, z: Math.floor(z / .6) * .6 + .3, on, ...o });
  lamp(6.4, -11.4, 1, { c: [1, .86, .55], p: 5 }); lamp(8.7, 9.6, 1, { c: [1, .88, .6], p: 5, bad: 1 }); lamp(15.1, 20.4, 1, { c: [1, .3, .16], p: 4, bad: .5, bulb: 1 }); lamp(4.2, 31.2, 1, { c: [.45, .85, .55], p: 3.2, bulb: 1 }); lamp(-11.2, 29.4, 1, { c: [.9, .82, .6], p: 2, bad: 1 });
  for (const [x, z] of [[2.5, 2], [-5, 5], [0, 5], [5, 5], [10.5, 5], [9.6, -5.6], [7, 0], [12.6, -2], [-4, 13], [1.6, 13], [-1, 8], [6, 9.6], [11.7, 9], [10, 18.6], [-9, 7.6], [-9, 11], [-7.4, 16.6]]) lamp(x, z, 0);
  gouges.push({ x: 17.8, z: -5, n: [0, 0, 1], y: 2.15, a: .35 }, { x: 21, z: -2, n: [-1, 0, 0], y: 1.9, a: -.3 }, { x: 14.2, z: 12.6, n: [1, 0, 0], y: 2.0, a: 1.35 }, { x: -12, z: 16, n: [1, 0, 0], y: 1.95, a: .5 }, { x: 5.3, z: -9.99, n: [0, 0, 1], y: 1.5, a: 0, skip: 1 });
  for (const [x, z, n] of [[14.2, -5, 1], [14.2, 8.2, 1], [14.2, 11, 1], [14.2, 19, 1], [16, 6.6, -1], [16, 10, -1], [16, 13.4, -1], [16, 18, -1]]) fakes.push({ x, z, n });
  P.compile(); return Object.assign(P, { doors, lamps, gouges, fakes, start: { x: 2.55, z: 3.05, yaw: .06 } });
}
