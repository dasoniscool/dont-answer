import { flood } from './audio/flood.js'; let G = {};
self.onmessage = e => { const { id, s, W, pen, grid } = e.data; if (grid) G = grid; const dist = new Float32Array(W * W), from = new Int32Array(W * W); flood(s, W, G.sp, G.next, pen, dist, from); self.postMessage({ id, dist, from }, [dist.buffer, from.buffer]); };
