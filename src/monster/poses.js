// Fixed test poses: each one pushes a different part of the rig as far as it must ever go.
import * as T from 'three'; const V = (x, y, z) => new T.Vector3(x, y, z), E = (x, y, z) => new T.Quaternion().setFromEuler(new T.Euler(x, y, z, 'YXZ'));
const spine = (r, x, y = 0, z = 0) => { for (const n of ['spine1', 'spine2', 'spine3', 'spine4', 'chest']) r.turn(n, x / 5, y / 5, z / 5); }, neck = (r, x, y = 0, z = 0) => { for (let i = 1; i < 8; i++) r.turn('neck' + i, x / 7, y / 7, z / 7); };
const hips = (r, x, y, z, rx = 0, ry = 0) => { r.bone.hips.position.set(x, y, z); r.turn('hips', rx, ry); };
const arms = (r, L, R, pl, pr, open, hq, hr) => { r.reach('armL', L, pl, open); r.reach('armR', R, pr, open); r.hand('L', hq); r.hand('R', hr); }, legs = (r, L, R, k = 1, open = -.9) => { for (const [s, p] of [['L', L], ['R', R]]) r.reach('leg' + s, p, V(p.x * 1.4, r.wp.hips.y * .6, p.z + 2 * k), open); };
const mir = q => new T.Quaternion(q.x, -q.y, -q.z, q.w);
export const POSES = {
  rest: r => {},
  stand: r => { hips(r, .02, 1.47, 0, .03); spine(r, .20, .05, .04); neck(r, .16, 0, -.10); r.turn('head', -.12, .06, -.16); r.update(); arms(r, V(.40, .44, .06), V(-.43, .43, .02), V(.9, 1.5, -1.2), V(-.95, 1.5, -1.2), .12, E(0, .3, -.12), E(0, -.3, .12)); r.curl('L', .22); r.curl('R', .30); legs(r, V(.16, .038, .10), V(-.17, .038, .02)); },
  fours: r => { hips(r, 0, 1.02, -.62, 1.02); spine(r, .42); neck(r, -.95); r.turn('head', -.62, 0, .22); r.turn('clavL', 0, 0, .35); r.turn('clavR', 0, 0, -.35); r.update(); arms(r, V(.52, .15, .62), V(-.56, .15, .30), V(1.5, 2.6, -.2), V(-1.5, 2.6, -.4), .25, E(-1.05, .25, .05), E(-1.05, -.25, -.05)); r.curl('L', -.05, .25); r.curl('R', -.05, .25); legs(r, V(.34, .038, -.40), V(-.36, .038, -.78), 1, -1.0); },
  up: r => { hips(r, 0, 1.50, 0, -.05); spine(r, -.25); neck(r, -.3); r.turn('clavL', 0, 0, .55); r.turn('clavR', 0, 0, -.55); r.turn('head', -.2); r.turn('jaw', .5); r.update(); arms(r, V(.62, 3.75, .2), V(-.60, 3.6, .3), V(1.6, 2.6, -.5), V(-1.6, 2.6, -.5), .15, E(3.0, 0, 0), E(3.0, 0, 0)); r.curl('L', .5, .35); r.curl('R', .5, .35); legs(r, V(.2, .038, .1), V(-.2, .038, 0)); },
  crouch: r => { hips(r, 0, .62, -.18, .85); spine(r, .95); neck(r, -.9); r.turn('head', -.5, .3); r.update(); arms(r, V(.34, .30, .55), V(-.30, .28, .50), V(1.4, 1.6, -.6), V(-1.4, 1.6, -.6), .9, E(-.5, 0, 0), E(-.5, 0, 0)); r.curl('L', .9); r.curl('R', .4); legs(r, V(.30, .038, .16), V(-.30, .038, .06), 1, -1.1); },
  twist: r => { hips(r, 0, 1.46, 0, 0, -.3); spine(r, .1, 1.25, .1); neck(r, .1, 1.7, .25); r.turn('head', 0, .5, .5); r.update(); arms(r, V(.55, .8, .75), V(-.75, 1.3, -.3), V(1.2, 1.2, -1), V(-1, .6, -1.5), .3, E(-.8, 1.2, 0), E(.2, -1.4, 0)); r.curl('L', 1.1); r.curl('R', -.15, .4); legs(r, V(.16, .038, .15), V(-.2, .038, -.1)); },
  scream: r => { POSES.stand(r); neck(r, -.45); r.turn('head', -.35, 0, .1); r.turn('jaw', 1.15); r.turn('jaw2', .25); r.bone.jaw.position.y -= .018; r.curl('L', .9, .3); r.curl('R', .9, .3); },
};
export function pose(r, n) { r.reset(); POSES[n](r); r.finish(); }
