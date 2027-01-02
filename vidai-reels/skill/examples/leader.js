// Smallest example with a leader: both dresses, a change of dress, hands. Not a story.
import * as W from "kit/world.js"; import { fr, marks } from "kit/engine.js"; import { hero, cmLook, ready } from "assets/people/cm_vijay.js";
export default { ready, DUR: 8, moods: [{ t: 0, m: "day" }], shots: [{ t: 0, tr: "cut", a: fr(0, 1.1, 0, 4.4, 0, 2) }, { t: 4, a: fr(0, 1.1, 0, 4.4, 12, 2) }],
 build(S) { W.ground(S.scene, W.mat(W.tex.cobble()), 60, 60, 4);
  S.actor(hero, [{ t: 0, at: [-.9, 0], to: [0, 0], d: 1, face: "happy" }, { t: 1, look: .8 }, { t: 1.15, pose: "point", look: .8, face: "smile" }, { t: 2, pose: "think", look: -.3, face: "think" }, { t: 3, pose: "pray", look: 0, face: "smile" }, { t: 3.6, look: "back", pose: "idle" }, { t: 4, hide: true }], { res: 1.3 });
  S.actor(cmLook, [{ t: 0, at: [0, 0], hide: true }, { t: 4, hide: false, pose: "hips", face: "proud" }, { t: 5, pose: "wave", face: "happy" }, { t: 6.2, pose: "cross", face: "calm" }], { res: 1.3 }); },
 hud: (() => { let m; return (g, t) => (m ||= marks({ handle: "@VidaiUnlock", logo: window.LOGO }))(g, t); })() };
