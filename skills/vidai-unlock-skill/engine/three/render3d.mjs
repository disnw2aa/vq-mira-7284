// called by t3d.py render: frames f3/CLIP/00000.jpg at 24 fps, 1920x1080. Safe to run again: keeps what is there. Stops by itself after T3D_STOP seconds.
import fs from "fs"; import { chromium } from "playwright";
const CH = process.env.CHROME || ["/usr/bin/google-chrome", "/usr/bin/chromium", "/usr/bin/chromium-browser"].find(f => fs.existsSync(f));
const clips = JSON.parse(fs.readFileSync("clips.json")), L = process.argv[2] ? process.argv[2].split(",") : Object.keys(clips);
const END = Date.now() + 1000 * (+process.env.T3D_STOP || 1e6); let left = 0;
for (const c of L) { const n = Math.ceil(clips[c].dur * 24) + 2, d = "f3/" + c; fs.mkdirSync(d, { recursive: true }); const f = i => `${d}/${String(i).padStart(5, "0")}.jpg`; const todo = Array.from({ length: n }, (_, i) => i).filter(i => !fs.existsSync(f(i))); if (!todo.length) continue; if (Date.now() > END) { left += todo.length; continue; }
  const b = await chromium.launch({ executablePath: CH, args: ["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"] }), p = await b.newPage(); await p.addInitScript(`window.CLIP=${JSON.stringify(c)}`); await p.goto("file://" + process.cwd() + "/v3d.html#still"); await p.waitForFunction("window.READY", null, { timeout: 120000 }); await p.evaluate(() => stage.setSize(1920, 1080)); const t0 = Date.now();
  let done = 0; for (const i of todo) { if (Date.now() > END) { left += todo.length - done; break; } done++; const u = await p.evaluate(t => { stage.renderAt(t); return stage.canvas.toDataURL("image/jpeg", .93); }, Math.min(i / 24, clips[c].dur)); fs.writeFileSync(f(i) + ".t", Buffer.from(u.split(",")[1], "base64")); fs.renameSync(f(i) + ".t", f(i)); }
  console.log(c, done, ((Date.now() - t0) / Math.max(1, done) / 1000).toFixed(2), "s each"); await b.close(); }
console.log(left ? `NOT FINISHED: ${left} frames left, run the same command again` : "3D DONE");
