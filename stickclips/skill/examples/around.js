// Example (24 s, no voice, no story): a place built on all sides and the camera moves of the last two references. Learn the moves, never reuse the picture.
// What to see: start from above, curve to the side, close past a lamp, through the door into the room, look back out of it, from behind the person, top view and down again, dive into a phone, tunnel, other world.
import * as W from "kit/world.js"; import * as X from "kit/scene.js"; import { fr, seg, io } from "kit/engine.js"; import { PEOPLE, PROPS, extra } from "kit/actor.js";
const A = PEOPLE.rich, B = PEOPLE.boy, C = PEOPLE.amma, FZ = -9.4, TX = 300;       // FZ = middle of the room in the north row; the door is at z = -6.4
let TUN = { a: fr(0, 0, 0, 1), b: fr(0, 0, 0, 1) }; const tunShot = { t: 20.1, tr: "zoom", d: .5, a: null, b: null };
{ const f = k => ({ l: [TX, 1.5, 200 - k - 6], p: [TX + .2, 1.6, 200 - k], f: 74 }); tunShot.a = { ...f(1), r: -.15 }; tunShot.b = { ...f(20), r: .25 }; }
export default {
  DUR: 24,
  moods: [{ t: 0, m: "day" }, { t: 8.2, m: "evening", d: 1.2 }, { t: 14.4, m: "morning", d: 1 }, { t: 20.1, m: "night", d: .2 }, { t: 21.2, m: "dream", d: .2 }],
  shots: [
    { t: 0, tr: "cut", a: fr(0, .9, 0, 9.5, 30, 52), b: fr(0, 1, 0, 6.8, 14, 34) },                                            // from high up, people are small
    { t: 1.9, tr: "arc", a: fr(0, 1.15, 0, 5.2, -44, 6), b: fr(0, 1.15, 0, 4.8, -58, 5) },                                    // down and round to the left side
    { t: 4, tr: "arc", way: -1, a: fr(0, 1.25, 0, 5.2, -148, 8), b: fr(0, 1.25, 0, 4.9, -166, 7) },                              // behind them: the other side of the square is seen
    { t: 6.1, tr: "through", d: 1.3, via: [[3.9, 1.7, -1.2], [4.6, 1.8, 2.4]], a: fr(0, 1.2, .2, 5.6, 34, 5), b: fr(0, 1.2, .2, 5, 24, 4) },   // close past the lamp
    { t: 8.4, tr: "through", d: 1.3, turn: .8, via: [[0, 1.55, -1.5], [0, 1.45, -6.4]], a: fr(.7, 1.3, FZ - .4, 2.7, 2, 2), b: fr(.7, 1.3, FZ - .4, 2.3, -8, 2) },   // in at the door
    { t: 10.7, tr: "arc", way: -1, a: fr(.5, 1.35, FZ, 2.4, 158, 2), b: fr(.5, 1.35, FZ, 2.2, 172, 3) },                          // turn round inside: back of the person, street outside
    { t: 12.6, tr: "through", d: 1.2, turn: .7, via: [[-.5, 1.7, FZ + .4], [0, 1.6, -6.6], [0, 1.7, -5.7]], a: fr(0, 1.1, .6, 5.6, 180, 14), b: fr(0, 1.1, .6, 5.6, 168, 22) },   // out again
    { t: 14.4, tr: "arc", d: 1, a: fr(0, .6, 0, 13, 205, 72), b: fr(0, .6, 0, 12.4, 222, 76) },                                // straight up: top view
    { t: 16.4, tr: "arc", d: 1, way: -1, a: fr(0, 1.1, 0, 5.2, 52, 5), b: fr(0, 1.1, 0, 4.9, 34, 5) },                                // down on the right side
    { t: 18.4, tr: "whip", a: fr(.02, 1.18, .62, 2.3, 300, 4), b: fr(.02, 1.18, .62, 1.9, 306, 3) },
    tunShot,
    { t: 21.2, tr: "zoom", d: .5, a: fr(TX, 1.4, 0, 9, -36, 12), b: fr(TX, 1.3, 0, 7.5, -20, 8) },
  ],
  build(S) {
    const s = S.scene, add = W.add, mat = W.mat;
    const sq = X.square(s, 0, 0, { w: 17, d: 13, skip: [["n", 1]], signs: { e1: "பழக்கடை", s0: "டீ கடை", w0: "துணிக்கடை" }, seed: 4 });
    // the shop that the camera flies into: room + fourth wall + sign
    const rm = W.room(s, 0, FZ, { w: 5.2, d: 6, h: 3.1, wall: "#2a7f8c", rug: "#c9563c" }); const wl = X.fourth(s, 0, FZ, { w: 5.2, d: 6, h: 3.1, wall: "#2a7f8c", out: "#f0c98a", win: 1, c: "#8c1f33" }); W.shelf(s, -1.4, FZ - 2.6, { seed: 3 }); add(s, W.box(5.9, .3, 6.5, .05), mat("#b8482e"), 0, 3.4, FZ); W.sign(s, "மணி ஸ்டோர்", 0, 4.1, FZ + 3.1, { w: 3.6, h: .9 }); W.awning(s, 0, 2.95, FZ + 3.2, 4.8, {});
    for (const [x, z] of [[4.3, .6], [-4.6, 2.6], [-4.4, -3.4], [5, -4]]) W.lamp(s, x, z); W.tree(s, -6, 4.2, { seed: 3, h: 4.4 }); W.tree(s, 6.2, 4.6, { seed: 6, h: 4 }); for (const [x, z] of [[-1.9, -5.7], [1.9, -5.7], [-7, .6], [7, -1]]) W.plant(s, x, z, { seed: x * 7 | 0 }); W.bunting(s, [-7, 4.6, -5], [7, 4.8, 5], { n: 24 });
    // one thing, three states
    const crate = (c, top) => { const g = W.group(s, 0, 0, 0); add(g, W.box(1.5, .5, .9, .04), mat(W.tex.plank(c, 5)), 0, .45, 0); for (const q of [-.55, .55]) add(g, W.cyl(.2, .2, .1, 20), mat("#3a2a20"), q, .2, .5, { r: [1.571, 0, 0] }); top(g); return g; };
    const ST = X.states([crate("#a9662f", g => { for (let i = 0; i < 9; i++) add(g, W.ball(.15, 16), mat("#f0902a"), (i % 5 - 2) * .27, .8, (i > 4 ? .2 : -.2)); }), crate("#6a5a50", g => { add(g, W.ball(.15, 16), mat("#8a6a3a"), -.4, .78, 0); }), crate("#f0b02a", g => { for (let i = 0; i < 18; i++) add(g, W.ball(.15, 16), mat("#ffd25e", { metalness: .5, roughness: .25 }), (i % 6 - 2.5) * .24, .8 + (i / 6 | 0) * .18, ((i / 6 | 0) % 2 - .5) * .2); })]);
    const phone = W.screen(s, .02, 1.18, .62, .5, .8, (g, w, h) => { g.fillStyle = "#150a52"; g.fillRect(0, 0, w, h); g.strokeStyle = "#4fe3ff"; g.lineWidth = w * .06; for (let i = 1; i < 5; i++) { g.beginPath(); g.arc(w / 2, h / 2, w * .1 * i, 0, 7); g.stroke(); } }, { ry: -.96 }); phone.visible = false;
    const tn = X.tunnel(s, TX, 1.5, 200);
    // other world
    W.ground(s, mat(W.tex.checker("#3a2a8c", "#4b38a8")), 60, 60, 3, TX, 0, .01); for (let i = 0; i < 12; i++) { const a = i / 12 * 6.28; W.sign(s, ["₹", "FREE", "★"][i % 3], TX + Math.sin(a) * 12, 2 + i % 3, Math.cos(a) * 12, { w: 1.6, h: 1.1, ry: a + Math.PI, bg: ["#e4473c", "#2f9f6b", "#3f8ae0"][i % 3] }); }
    S.actor(A, [{ t: 0, at: [-1.25, .5], dir: 70, pose: "hip", face: "proud" }, { t: 1.9, pose: "point", face: "happy", talk: true }, { t: 4, pose: "explain", face: "smile" }, { t: 6.1, pose: "think", face: "doubt", talk: false }, { t: 8, hide: true }, { t: 12.4, hide: false, at: [-1.25, .5], dir: 70, pose: "hips", face: "angry" }, { t: 14.4, pose: "shock", face: "shock" }, { t: 16.4, pose: "cheer", face: "laugh" }]);
    S.actor(B, [{ t: 0, at: [1.3, .3], dir: -80, pose: "wave", face: "happy" }, { t: 2.6, pose: "both", face: "awe" }, { t: 6.1, pose: "cheer", face: "laugh" }, { t: 12.6, pose: "scratch", face: "worry" }, { t: 16.4, pose: "cheer", face: "laugh" }]);
    S.actor(C, [{ t: 0, at: [.6, 0, FZ - .5], dir: 0, pose: "count", face: "happy" }, { t: 9.6, pose: "give", face: "smile", talk: true }, { t: 11, pose: "wave" }]);
    for (let i = 0; i < 5; i++) { const a = i / 5 * 6.28 + .6; S.actor(extra(i * 3 + 2), [{ t: 0, at: [Math.sin(a) * 5, Math.cos(a) * 4.2], dir: [0, 0], face: "calm" }, { t: 4 + i * .2, face: "laugh", pose: "laugh" }, { t: 14.4, face: "shock", pose: "shock" }], { res: .6, fps: 15 }); }
    S.actor(B, [{ t: 21, at: [TX, 0], hide: true }, { t: 21.01, hide: false, dir: 20, pose: "shock", face: "awe" }, { t: 22.3, pose: "cheer", face: "laugh" }]);
    return t => { ST.show(t < 8.4 ? 0 : t < 16.2 ? 1 : 2, t, 16.2); wl.door(io(seg(t, 7.3, 8.1))); wl.live(S.cam, true); tn.live(t); phone.visible = t > 18 && t < 21; phone.live && phone.live(t); };
  },
};
