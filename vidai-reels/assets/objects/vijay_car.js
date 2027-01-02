// dark blue SUV seen from the side, real window holes, golden front seat (.seat), .roll(d). People inside: h 1.28, y .52, z .35, front x +.5, back x -.76
import * as W from "kit/world.js";
/* Vijay's car from the side: front on the right, real window holes, golden front seat */
export function suv(p, x, z) { const g = W.group(p, x, 0, z), M = W.mat("#24479c", { roughness: .22, metalness: .15 }), ch = W.mat("#dfe3ec", { metalness: .6, roughness: .25 });
  W.add(g, W.extrude([[-2.45, .5], [2.4, .5], [2.52, .8], [2.45, 1.08], [1.45, 1.24], [.74, 2.12], [.55, 2.18], [-2.15, 2.18], [-2.42, 1.9], [-2.5, 1.1]], 1.9, .05, 2, [[[.02, 1.2], [1.2, 1.2], [.62, 1.98], [.02, 1.98]], [[-1.36, 1.2], [-.14, 1.2], [-.14, 1.98], [-1.36, 1.98]], [[-2.25, 1.2], [-1.52, 1.2], [-1.52, 1.98], [-2.12, 1.98]]]), M, 0, 0, -.95);
  W.add(g, W.box(4.5, .34, 1.7, .05), W.mat("#15161e"), 0, .36, 0); W.add(g, W.box(4.95, .1, 1.98, .04), ch, 0, .58, 0); W.add(g, W.box(1.9, .07, 1.5, .03), ch, -.8, 2.25, 0);
  const wh = [-1.55, 1.55].map(q => { for (const s of [-1, 1]) W.add(g, W.cyl(.52, .52, .06, 32), W.mat("#15161e"), q, .5, s * .97, { r: [1.571, 0, 0] }); return [-1, 1].map(s => W.wheel(W.group(g, q, .44, s * .93, 1.571), 0, 0, 0, .44, .26)); }).flat();
  for (const q of [-.06, -1.44, 1.24]) W.add(g, W.box(.025, .66, .02, .005), W.mat("#16306e"), q, .88, 1.0); for (const q of [.16, -1.2]) W.add(g, W.box(.22, .05, .05, .02), ch, q, 1.07, 1.01); W.add(g, W.box(.2, .17, .26, .06), M, 1.16, 1.3, 1.12);
  W.add(g, W.box(.1, .2, .5, .04), W.glow("#fff6d0"), 2.47, .96, .6); W.add(g, W.box(.08, .24, .4, .04), W.glow("#ff5548"), -2.5, 1.12, .66);
  const gold = W.mat("#ffc21f", { metalness: .35, roughness: .25, emissive: "#b06a00", emissiveIntensity: .75 }); g.seat = W.group(g); W.add(g.seat, W.box(.17, .62, .6, .07), gold, .13, 1.42, .55, { r: [0, 0, .1] }); W.add(g.seat, W.box(.14, .2, .36, .06), gold, .08, 1.82, .55); const gr = W.mat("#8a90a4"); W.add(g, W.box(.15, .55, .6, .07), gr, -1.24, 1.38, .5, { r: [0, 0, .1] });
  W.add(g, W.torus(.17, .03), W.mat("#15161e"), .74, 1.36, .5, { r: [0, 1.1, 0] }); g.roll = d => wh.forEach(w => w.rotation.x = d / .44); return g; }
