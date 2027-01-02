// son Sabarinathan (son, student, engin) and father Rajendran (dad, dadCap) of the driver reel. Use again only for the same two people.
export const son = { h: 1.7, seed: 71, hair: { style: "short", color: "#17151c" }, moustache: "#17151c", top: { style: "shirt", color: "#17a08f", button: "#d7fff6" }, low: { style: "pants", color: "#26345e" }, shoe: "#3a2418", pocket: true };
export const student = { ...son, h: 1.5, seed: 72, moustache: null, hair: { style: "side", color: "#17151c" }, top: { style: "shirt", color: "#ffffff", short: true }, low: { style: "pants", color: "#26408a" } };
export const engin = { ...son, seed: 73, hat: { style: "peak", color: "#ffcf2e", band: "#e88a1a" }, top: { style: "vest", color: "#ff8a2a", color2: "#fff07a" } };
export const dad = { h: 1.66, seed: 75, build: 1.08, hair: { style: "sides", color: "#b9bcc6" }, moustache: "#c9ccd4", brow: "#8a8d98", top: { style: "shirt", color: "#d9b36a", button: "#6b4a1c" }, low: { style: "pants", color: "#7a5a34" }, shoe: "#3a2418", pocket: true };
export const dadCap = { ...dad, seed: 76, hat: { style: "peak", color: "#c79a55", band: "#6b3a1c" } };
