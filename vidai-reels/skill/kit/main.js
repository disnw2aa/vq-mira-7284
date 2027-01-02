import story from "STORY"; import { makeStage } from "./engine.js"; import { player } from "./player.js";
const F = window.FONTS || []; (async () => { await Promise.all(F.map(async ([n, w, u, r]) => { const f = new FontFace(n, `url(${u})`, { weight: w, unicodeRange: r }); await f.load(); document.fonts.add(f); }));
  if (window.LOGO) { const i = new Image(); i.src = window.LOGO; await i.decode(); window.LOGOIMG = i; }
  await story.ready; const stage = makeStage(story); window.DUR = story.DUR; window.stage = stage; window.HQ = 1; if (location.hash === "#still") { document.body.append(stage.canvas); window.READY = 1; return; }
  player(stage, t => stage.renderAt(t), story.DUR, { name: window.NAME || "vidai-reel", audio: window.VOICE || null }); window.READY = 1; })();
