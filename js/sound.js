// Every sound is made here as it plays. Quiet, and off until asked for.
let ac, out, hum, on = false;
const env = (g, t, a, d, v) => { g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(v, t + a); g.gain.exponentialRampToValueAtTime(.0001, t + a + d); };
function tone(f, t, d, v, type = 'sine') { const o = ac.createOscillator(), g = ac.createGain(); o.type = type; o.frequency.value = f; env(g, t, .004, d, v); o.connect(g).connect(out); o.start(t); o.stop(t + d + .1); }
function noise(t, d, f, q, v) { const n = Math.ceil(ac.sampleRate * d), b = ac.createBuffer(1, n, ac.sampleRate), a = b.getChannelData(0); for (let i = 0; i < n; i++) a[i] = Math.random() * 2 - 1; const s = ac.createBufferSource(), l = ac.createBiquadFilter(), g = ac.createGain(); s.buffer = b; l.type = 'bandpass'; l.frequency.value = f; l.Q.value = q; env(g, t, .01, d, v); s.connect(l).connect(g).connect(out); s.start(t); }
export const isOn = () => on;
export function toggle() {
  if (!ac) {
    ac = new (window.AudioContext || window.webkitAudioContext)(); out = ac.createGain(); const c = ac.createDynamicsCompressor(); out.connect(c).connect(ac.destination);
    hum = ac.createGain(); hum.gain.value = 0; const lp = ac.createBiquadFilter(); lp.type = 'lowpass'; lp.frequency.value = 260; for (const [f, v] of [[52, .5], [104.6, .3], [157, .12]]) { const o = ac.createOscillator(), g = ac.createGain(); o.type = 'triangle'; o.frequency.value = f; g.gain.value = v; o.connect(g).connect(lp); o.start(); } lp.connect(hum).connect(out);
  }
  on = !on; ac.resume(); out.gain.setTargetAtTime(on ? .55 : 0, ac.currentTime, .05); return on;
}
export const mute = q => { if (ac) q ? ac.suspend() : on && ac.resume(); };
const play = f => (...a) => { if (on && ac) f(ac.currentTime + .01, ...a); };
export const motor = play((t, go) => hum.gain.setTargetAtTime(go ? .32 : 0, t, go ? .25 : .12));
export const ding = play(t => { tone(1318, t, 1.1, .16); tone(2637, t, .5, .04); tone(1046, t + .32, 1.4, .15); tone(2093, t + .32, .6, .03); });
export const gate = play(t => { for (let i = 0; i < 9; i++) { noise(t + i * .075 + Math.random() * .02, .05, 2600 + 900 * Math.random(), 5, .12); } noise(t + .8, .14, 320, 2, .4); });
export const click = play(t => { noise(t, .025, 1900, 3, .3); tone(420, t, .05, .05, 'square'); });
export const thud = play(t => { noise(t, .09, 170 + Math.random() * 120, 1.4, .32); });
