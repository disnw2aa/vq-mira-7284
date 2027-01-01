// people of the reel "போலீஸ் ஸ்டேஷன்ல திருட்டு"
const K = "#c99a50", K2 = "#6b3a1c", H = "#17151c", kh = { style: "uniform", color: K, color2: K2 }, pt = { style: "pants", color: "#a97a3a" };
export const AETTU = { h: 1.68, seed: 31, build: 1.28, hair: { style: "sides", color: "#3a3540" }, moustache: "#2a2530", brow: "#2a2530", top: kh, low: pt, shoe: "#3a1d10" };
export const WRITER = { h: 1.8, seed: 33, build: .84, hair: { style: "side", color: H }, glasses: "#3f7fb5", top: { ...kh, color: "#d3a75e" }, low: pt, shoe: "#3a1d10" };
export const CONST = { h: 1.66, seed: 37, build: .95, hair: { style: "spike", color: "#2b1a14" }, top: { ...kh, color: "#c08f45" }, low: pt, shoe: "#3a1d10" };
export const TEA = { h: 1.76, seed: 41, hair: { style: "short", color: H }, moustache: H, top: { style: "check", color: "#f07a1f", color2: "#a83d10", short: true }, low: { style: "veshti", color: "#f6f2e6", border: "#2b6f9f" }, towel: "#d62f2f", shoe: "#f07a1f" };
export const INSP = { ...TEA, hat: { style: "peak", color: "#b98440", band: "#b32b32" }, top: { style: "uniform", color: "#cf9c4a", color2: "#4a2614" }, low: { style: "pants", color: "#b07f3a" } };
export const KAIDHI = { h: 1.56, seed: 43, build: .8, hair: { style: "spike", color: "#4a2a1a" }, top: { style: "stripe", color: "#f5f1e6", color2: "#3a6aa8", short: true }, low: { style: "stick" }, shoe: "#5a3320", nobutton: true };
export const THIEF = { h: 1.74, seed: 47, hair: { style: "short", color: H }, mask: "#15182a", hat: { style: "hood", color: "#232842" }, nobutton: true, top: { style: "shirt", color: "#2a3052" }, low: { style: "pants", color: "#1d2138" }, shoe: "#f07a1f" };
