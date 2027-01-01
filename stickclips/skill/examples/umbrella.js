// Example story (our own, 24 s, no voice): shows how a story file is written. Never reuse its story, only the way it is built.
import * as W from "kit/world.js"; import { fr, marks, seg, io, back } from "kit/engine.js"; import { PEOPLE, PROPS, extra } from "kit/actor.js";
const U = ["#e4473c", "#f0b02a", "#2fa36b", "#3f8ae0", "#e07bb0"], TOP = [0, 60], RM = 200;      // places: street x 0, office x 200
const teaman = PEOPLE.teaman, rich = PEOPLE.rich, boy = PEOPLE.boy, amma = PEOPLE.amma;
export default {
  DUR: 24, big: [[3.2, "hook"], [11, "laugh"], [20, "twist"]],   // the 3 best moments: planned first, checked most
  moods: [{ t: 0, m: "day" }, { t: .9, m: "storm", d: .8 }, { t: 5.6, m: "evening", d: .5 }, { t: 12.4, m: "room", d: .2 }, { t: 17, m: "storm", d: .2 }, { t: 21.3, m: "evening", d: 1 }],
  shots: [
    { t: 0, tr: "cut", a: fr(-.4, 1.75, 1.4, 9, 14, 7), b: fr(-1, 1.5, 1.6, 6, 5, 5) },
    { t: 2, a: fr(-1, 1.45, 1.9, 5.6, -14, 3), b: fr(-1, 1.45, 1.9, 5, -8, 3), hits: [[3.1, .86]] },
    { t: 4, a: fr(1.4, 2.3, 0, 13, 24, 13), b: fr(2, 2, 0, 11, 14, 10) },
    { t: 5.6, tr: "sky", a: fr(.4, 1.6, 1.5, 9.5, -10, 5), b: fr(.6, 1.4, 2, 7.6, -3, 4) },
    { t: 8, a: fr(2.1, 1.15, 3, 3.9, 12, 2), b: fr(2.1, 1.2, 3, 3.4, 6, 2) },
    { t: 10.2, a: fr(.6, 1.35, 2.6, 6, -20, 6), b: fr(.55, 1.3, 2.6, 5.2, -10, 5), shake: [[11, .05]] },
    { t: 12.4, tr: "pan", a: fr(RM, 1.55, -1.6, 7, 12, 4), b: fr(RM + .1, 1.6, -1.8, 5.6, 5, 3) },
    { t: 14.8, tr: "whip", a: fr(RM + .55, 1.85, -2.6, 4.4, 0, 0), b: fr(RM + .55, 1.9, -2.6, 3.9, -3, 0) },
    { t: 17, tr: "pan", dir: -1, a: fr(0, .8, 7, 9, 0, 26), b: fr(0, .8, 7, 9.5, 8, 38) },
    { t: 18.6, tr: "glide", d: 1.4, a: fr(0, 1, 8, 15, 0, 74), b: fr(0, 1, 8, 13.5, 4, 80) },
    { t: 21.3, a: fr(-1.1, 1.45, 2.4, 4.4, 8, 2), b: fr(-1.2, 1.35, 2.4, 3.6, 2, 2), hits: [[22.3, .9]] },
  ],
  build(S) {
    const s = S.scene, add = W.add, mat = W.mat;
    // street
    W.ground(s, mat(W.tex.cobble("#cdb9a6", "#8d7867")), 60, 60, 4.2); W.ground(s, mat(W.tex.grass("#67b84a")), 260, 260, 6, 0, 0, -.03);
    W.house(s, -6.6, -4.5, { style: "tiled", w: 5.4, floors: 1, wall: "#f4d9a0", shutter: "#2a7f8c", seed: 3 }); W.house(s, -.6, -5.6, { style: "flat", w: 5.2, floors: 2, wall: "#9fd3c7", shutter: "#d0563c", doorC: "#7a3a1c", seed: 5 }); W.house(s, 5.4, -5, { style: "gable", w: 5, floors: 2, wall: "#f0b7a4", shutter: "#2456a8", seed: 8, shop: { text: "ராஜா குடை கடை", color: "#6b2a96", bg: "#4a1c6b" } }); W.house(s, 11.4, -5.4, { style: "tiled", w: 5.4, floors: 2, wall: "#bfd58a", seed: 9 }); W.house(s, -12.6, -5.2, { style: "flat", w: 5, floors: 3, wall: "#e9c3d4", shutter: "#2fa36b", seed: 11 });
    W.stall(s, -1.6, .2, { text: "மணி டீ கடை", goods: g => { add(g, W.lathe([[0, 0], [.2, 0], [.25, .2], [.17, .36], [.06, .42], [0, .43]], 32, true), mat("#d9dbe4", { metalness: .6, roughness: .25 }), .75, .99, .4); for (let i = 0; i < 4; i++) add(g, W.cyl(.05, .04, .12, 14), mat("#c8752e"), -.9 + i * .16, 1.05, .5); } });
    W.palm(s, 8.6, -1.6, { seed: 2 }); W.palm(s, -9.6, -1.2, { seed: 5, h: 7 }); W.tree(s, 4.4, -1.4, { seed: 4, h: 4 }); W.tree(s, -5.2, -.6, { seed: 7, h: 4.4, color: "#5aa838" }); for (const [x, z] of [[-3.6, 1.1], [3, -2.2], [6.8, -1.9], [-8, -1]]) W.plant(s, x, z, { seed: x * 3 | 0, flower: "#f0b02a" }); const lamps = [W.lamp(s, 2.6, 1), W.lamp(s, -4.6, 3)]; W.bunting(s, [-9, 5, -2.2], [9, 5.2, -2.2], { n: 26 }); W.hill(s, -30, -46, 26, 13); W.hill(s, 20, -52, 34, 16, "#8cc766"); const au = W.auto(s, 12, 3.2, { ry: -1.57 }); W.clock(s, 1.35, -1.2, { h: 3.1, r: .5 }).time(8.4);
    const wet = W.rain(s, { at: [0, 0, 5], area: 20 }), money = W.burst(s, { kind: "money", at: [.4, 1.6, 2.6], t0: 10.9, n: 40, spread: 2.6, up: 3 });
    // office
    W.room(s, RM, 0, { wall: "#5b3f8c", floor: "#8a5a34", rug: "#c9563c", panel: "#4a2a5e" }); W.shelf(s, RM - 3, -2.6, { seed: 4 }); W.desk(s, RM + 2.3, -1.2, {}); W.plant(s, RM - 1.9, -2.4, { s: 1.4 });
    const bill = W.screen(s, RM + .55, 1.95, -2.82, 2.1, 1.7, (g, w, h, t) => { g.fillStyle = "#fff6e2"; g.fillRect(0, 0, w, h); g.textBaseline = "middle"; const row = (a, b, i, c = "#2a2434", on = 1) => { if (on <= 0) return; g.globalAlpha = Math.min(1, on * 4); g.fillStyle = c; g.font = `700 ${h * .1}px NT,sans-serif`; g.textAlign = "left"; g.fillText(a, w * .07, h * (.2 + i * .15)); g.textAlign = "right"; g.font = `800 ${h * .12}px HEAD,NT`; g.fillText(b, w * .93, h * (.2 + i * .15)); g.globalAlpha = 1; }; const n = Math.round(1000 * io((t - 13) / 1.4)); row("Free குடை", String(n), 0); row("ஒரு குடை", "₹150", 1, "#2a2434", (t - 14.2) * 3); g.fillStyle = "#2a2434"; g.fillRect(w * .07, h * .49, w * .86, 4); row("நஷ்டம்?", "₹" + (Math.round(150 * io((t - 15) / 1)) * 1000).toLocaleString("en-IN"), 2.5, "#d6262e", (t - 15) * 3); if (t > 16) { g.strokeStyle = "#d6262e"; g.lineWidth = h * .02; g.beginPath(); g.ellipse(w * .7, h * .575, w * .27 * back((t - 16) / .25), h * .1, -.04, 0, 7); g.stroke(); } });
    // umbrellas of the last picture: seen from above they become one big sign
    const um = [], dome = W.lathe([[0, .42], [.2, .39], [.42, .27], [.6, .05]], 8), P = []; for (let r = 0; r < 7; r++) for (let c = 0; c < 7; c++) P.push([(c - 3) * 1.25, 5 + r * 1.15]); const tops = P.map(([x, z], i) => { const g = W.group(s, x, 0, z); add(g, dome, mat(U[i % 5], { side: 2 }), 0, 1.75, 0); const q = W.picture(g, .72, .36, (k, w, h) => W.words(k, ["மணி", "டீ கடை"], w, h, { c: "#fff", stroke: "#1b1b24" }), 0, 2.2, 0, { r: [-1.571, 0, 0], px: 192 }); q.material.transparent = true; q.castShadow = false; um.push(g); return g; });
    // people
    S.actor(teaman, [{ t: 0, at: [-1.7, 1.55], face: "smile", look: .3, pose: "hip" }, { t: 1, face: "happy", look: .6, pose: "give", prop: PROPS.umbrella(U[0]) }, { t: 2.9, face: "laugh", look: .8, talk: true, prop: null, pose: "cheer" }, { t: 5.5, at: [-1.5, 1.6], face: "happy", talk: false, look: 0, pose: "wave" }, { t: 7.6, look: .8, pose: "hips", face: "proud" }, { t: 21, at: [-1.4, 2.3], look: 0, face: "sly", pose: "hold", prop: PROPS.tea }, { t: 22.3, face: "smug", look: .2 }], {});
    S.actor(boy, [{ t: 0, at: [2.2, 2.6], to: [-.3, 2.1], d: 1.3, face: "sad", pose: "both", sweat: 1 }, { t: 1.6, look: -.6, face: "shock", pose: "shock", sweat: 0 }, { t: 2.5, face: "happy", pose: "umb", prop: PROPS.umbrella(U[3]), look: -.5 }, { t: 3.9, to: [4.4, 4.2], d: 2, face: "happy" }, { t: 6, hide: true }]);
    S.actor(amma, [{ t: 0, at: [4.6, 1], hide: true }, { t: 3.4, hide: false, to: [.9, 1.7], d: 1.4, prop: PROPS.umbrella(U[4]), pose: "umb", face: "smile" }, { t: 5.5, hide: true }]);
    S.actor(rich, [{ t: 0, at: [2.1, 3], hide: true }, { t: 5.5, hide: false, face: "doubt", look: -.7, pose: "think" }, { t: 7.9, face: "laugh", look: -.3, pose: "laugh", talk: true }, { t: 10, at: [1.6, 2.7], look: -.8, face: "laugh", pose: "point" }, { t: 10.8, face: "happy", pose: "cheer", jump: .25 }, { t: 12.3, at: [RM - .85, -1.5], look: .8, pose: "point", face: "smug", talk: true }, { t: 15, look: .4, face: "laugh", pose: "laugh" }, { t: 16.9, hide: true }]);
    S.actor(teaman, [{ t: 0, at: [-.5, 2.6], hide: true }, { t: 10, hide: false, look: .8, face: "calm", pose: "hold", prop: PROPS.tea }, { t: 12.2, hide: true }]);
    const crowd = P.map(([x, z], i) => S.actor(extra(i + 2), [{ t: 0, at: [x + .1, z], hide: true }, { t: 16.7, hide: false, pose: "pointup", face: i % 3 ? "happy" : "smile", look: i % 2 ? .4 : -.4 }, { t: 21.2, hide: true }], { res: .4, fps: 8 }));
    [[-3.6, 2.2], [3.4, .2], [5.4, 1.2]].forEach(([x, z], i) => S.actor(extra(40 + i * 7), [{ t: 0, at: [x, z], look: i ? -.6 : .6, face: "calm" }, { t: 7.9, face: "laugh", pose: "laugh" }, { t: 12, face: "calm", pose: "idle" }, { t: 21, face: "shock", pose: "shock" }], { res: .7, fps: 15 }));
    return t => { wet.update(t, t < 5.6 ? seg(t, .9, 1.5) : t > 16.7 && t < 21.4 ? 1 : 0, S.cam); money.update(t); bill.live(t); const d = 12 - t * 3; au.position.x = d; au.roll(12 - d); tops.forEach((g, i) => { g.visible = t > 16.7 && t < 21.3; g.position.y = Math.sin(t * 5 + i) * .03; g.rotation.y = Math.sin(t * 1.4 + i) * .04; }); };
  },
  hud: (() => { let m; return (g, t) => (m ||= marks({ handle: "@Tamilclipstar", logo: window.LOGO }))(g, t); })(),
};
