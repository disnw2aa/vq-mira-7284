// Example (20 s, no story): hands on real things, work with the whole body, give and take, walking styles, listening, small accidents. Learn the way, never reuse the picture.
import * as W from "kit/world.js"; import * as X from "kit/scene.js"; import { fr, seg, io } from "kit/engine.js"; import { PEOPLE, PROPS, extra } from "kit/actor.js";
const R = { ...PEOPLE.rich }, B = { ...PEOPLE.boy }, M = { ...PEOPLE.amma }, G = { ...PEOPLE.guard };
export default {
  DUR: 20, moods: [{ t: 0, m: "day" }],
  shots: [
    { t: 0, tr: "cut", a: fr(.1, 1.1, 0, 4.9, 10, 4), b: fr(.25, 1.1, 0, 4.5, 2, 4) },
    { t: 4, tr: "arc", a: fr(0, 1.15, 0, 4.6, -20, 4), b: fr(0, 1.15, 0, 4.2, -8, 4) },
    { t: 8, a: fr(12, 1.1, 0, 4.6, 8, 4), b: fr(12, 1.15, 0, 4.2, 0, 4) },
    { t: 12, a: fr(24, 1.1, 0, 5.6, 0, 4), b: fr(24, 1.1, 0, 5.6, 0, 4) },
    { t: 16, a: fr(36, 1.15, 0, 4.4, -6, 3), b: fr(36, 1.2, 0, 3.9, 2, 3) },
  ],
  build(S) {
    const s = S.scene, add = W.add, mat = W.mat; W.ground(s, mat(W.tex.cobble("#cdb9a6", "#8d7867")), 120, 60, 4); for (let i = -2; i < 11; i++) W.house(s, i * 5.2, -5, { w: 5, floors: 1 + i % 2 * 1, wall: ["#f4d9a0", "#9fd3c7", "#f0b7a4"][(i + 3) % 3], seed: i + 20 });
    // 1. a heavy crate is pushed, 2. a board is hung, 3. money changes hands, 4. four ways to walk, 5. talk and listen
    const box = W.group(s, .75, 0, 0); add(box, W.box(1, .95, .8, .04), mat(W.tex.plank("#a9662f", 4)), 0, .48, 0); const bx = t => .75 + io(seg(t, 1, 3.4)) * .55;
    const boy = S.actor(B, [{ t: 0, at: [-.45, .1], to: [-.02, .1], d: .5, look: .9, face: "happy" }, { t: .9, pose: "push", touch: t => [bx(t) - .42, .97, .3], hands: 2, feel: [[0, "grit"], [1.1, "wince"], [1.9, "grit"]], sweat: 1, to: [.53, .1], d: 2.5 }, { t: 3.45, touch: null, pose: "wipe", look: .2, face: "relief", sweat: 0 }, { t: 3.9, hide: true }]);
    const post = W.group(s, .55, 0, -.1); add(post, W.cyl(.05, .05, 2.1, 12), mat("#7a4a2c"), 0, 1.05, 0); const plate = W.sign(post, "டீ ₹10", 0, 1.35, .08, { w: .95, h: .55 }); post.visible = false;
    const rich = S.actor(R, [{ t: 0, at: [-.35, 0], hide: true }, { t: 3.9, hide: false, dir: 70, face: "curious" }, { t: 6.4, pose: "rubhands", face: "sly", look: .3 }, { t: 7.1, head: PROPS.leaf, feel: [[.25, "shock"], [.6, "pout"]], gaze: 0 }, { t: 7.9, hide: true }]); S.use(rich, 4.7, () => [.2, 1.2 + (plate.userData.k || 0), .02], { d: 1.3, before: "suspect", after: "proud" });
    const am = S.actor(M, [{ t: 0, at: [11.5, 0], hide: true }, { t: 7.9, hide: false, look: .8, face: "smile", talk: true }, { t: 8.5, talk: false }, { t: 11.9, hide: true }]), gu = S.actor(G, [{ t: 0, at: [12.5, 0], hide: true }, { t: 7.9, hide: false, look: -.8, face: "angry", pose: "stop" }, { t: 8.7, pose: "idle", face: "doubt" }, { t: 10.2, look: .1, pose: "chin", face: "smug" }, { t: 11.1, hatSlip: 1, pose: "idle", face: "shock" }, { t: 11.9, hide: true }]); S.handOver(am, gu, PROPS.cash, 9.5, { thanks: "sly" });
    ["proud", "scared", "tired", "happy"].forEach((w, i) => S.actor([R, B, extra(6), M][i], [{ t: 0, at: [22.9 + i * .72 - .25, .1 - i * .05], walk: w, face: ["proud", "fear", "sad", "happy"][i], hide: true }, { t: 11.9, hide: false, look: .9, to: [22.9 + i * .72 + .35 + [0, .1, -.1, .1][i], .1 - i * .05], d: 2.4 }, { t: 14.4, look: .1 }, { t: 15.9, hide: true }]));
    const sp = S.actor(R, [{ t: 0, at: [35.45, 0], hide: true }, { t: 15.9, hide: false, look: .6, talk: true, feel: [[0, "happy"], [1, "sly"], [2, "angry"], [2.8, "laugh"]] }, { t: 18.2, pose: "explain" }]); S.actor(B, [{ t: 0, at: [36.35, .1], hide: true }, { t: 15.9, hide: false, look: -.5, listen: sp, feel: [[.6, "curious"], [1.5, "doubt"], [2.5, "worry"], [3.2, "smile"]] }]);
    return t => { box.position.x = bx(t); box.visible = t < 3.9; post.visible = t > 3.8 && t < 7.9; plate.userData.k = io(seg(t, 5.05, 5.9)) * .5; plate.position.y = 1.15 + plate.userData.k; };
  },
};
