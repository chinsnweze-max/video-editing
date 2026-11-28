// Generate my overlay graphics as SVG + transparent PNG into ../assets/graphics.
// - Hand-drawn white arrows: drawn with rough.js (MIT); the output is original.
// - Sparkles: original 4-point star shapes.
// - Camera sticker: Lucide "camera" icon (ISC) on a white die-cut sticker border.
// Usage (from remotion/): node scripts/make_graphics.mjs [outdir]
import fs from "node:fs";
import path from "node:path";
import { createRequire } from "node:module";
import rough from "roughjs/bundled/rough.esm.js";
const require = createRequire(import.meta.url);
const { chromium } = require("playwright");

const out = path.resolve(process.argv[2] || "../assets/graphics");
fs.mkdirSync(out, { recursive: true });
const gen = rough.generator();
const svgDoc = (w, h, body) =>
  `<svg xmlns="http://www.w3.org/2000/svg" width="${w}" height="${h}" viewBox="0 0 ${w} ${h}">${body}</svg>`;
const pathsOf = (drawable, stroke, sw) =>
  gen.toPaths(drawable).map(p =>
    `<path d="${p.d}" fill="none" stroke="${stroke}" stroke-width="${sw}" stroke-linecap="round" stroke-linejoin="round"/>`).join("");

// ---- arrows ----
function arrow(name, pts, { w = 600, h = 400, seed = 1, color = "#FFFFFF", sw = 9 } = {}) {
  const opts = { seed, roughness: 1.6, bowing: 1.2, stroke: color, strokeWidth: sw, disableMultiStroke: false };
  const body = pathsOf(gen.curve(pts, opts), color, sw);
  // arrowhead from the direction of the last segment
  const [x1, y1] = pts[pts.length - 2], [x2, y2] = pts[pts.length - 1];
  const ang = Math.atan2(y2 - y1, x2 - x1), L = 48, spread = 0.5;
  const head = [ang + Math.PI - spread, ang + Math.PI + spread].map(a =>
    pathsOf(gen.line(x2, y2, x2 + L * Math.cos(a), y2 + L * Math.sin(a), { ...opts, seed: seed + 7 }), color, sw)).join("");
  return [name, svgDoc(w, h, body + head)];
}
const graphics = [
  arrow("arrow_straight", [[60, 330], [250, 230], [420, 140], [540, 70]], { seed: 3 }),
  arrow("arrow_curve_right", [[60, 340], [170, 150], [340, 80], [540, 150]], { seed: 5 }),
  arrow("arrow_curve_down", [[80, 60], [300, 40], [470, 140], [500, 340]], { seed: 8 }),
  arrow("arrow_short_up", [[300, 360], [290, 250], [305, 140], [300, 50]], { seed: 11 }),
  arrow("arrow_loop", [[50, 300], [200, 330], [300, 220], [230, 130], [160, 200], [260, 300], [420, 260], [550, 120]], { seed: 13 }),
  arrow("arrow_swoosh_left", [[540, 80], [400, 260], [230, 330], [70, 280]], { seed: 17 }),
];

// ---- sparkles (original 4-point stars) ----
const star = (cx, cy, r, pinch = 0.18) => {
  const k = r * pinch;
  return `M${cx},${cy - r} C${cx + k},${cy - k} ${cx + k},${cy - k} ${cx + r},${cy} ` +
         `C${cx + k},${cy + k} ${cx + k},${cy + k} ${cx},${cy + r} ` +
         `C${cx - k},${cy + k} ${cx - k},${cy + k} ${cx - r},${cy} ` +
         `C${cx - k},${cy - k} ${cx - k},${cy - k} ${cx},${cy - r}Z`;
};
const glow = `<defs><filter id="g" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="6" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter></defs>`;
graphics.push(["sparkle_single", svgDoc(300, 300, `${glow}<path filter="url(#g)" fill="#FFFFFF" d="${star(150, 150, 120)}"/>`)]);
graphics.push(["sparkle_cluster", svgDoc(400, 400, `${glow}<g filter="url(#g)" fill="#FFFFFF">
  <path d="${star(170, 210, 140)}"/><path d="${star(320, 90, 55)}"/><path d="${star(330, 300, 30)}"/></g>`)]);
graphics.push(["sparkle_cluster_pink", svgDoc(400, 400, `${glow}<g filter="url(#g)" fill="#F6C1DC">
  <path d="${star(170, 210, 140)}"/><path d="${star(320, 90, 55)}"/><path d="${star(330, 300, 30)}"/></g>`)]);

// ---- camera sticker (Lucide camera, ISC) ----
const cam = fs.readFileSync(require.resolve("lucide-static/icons/camera.svg"), "utf8");
const inner = cam.replace(/^[\s\S]*?<svg[^>]*>/, "").replace(/<\/svg>\s*$/, "");
const camLayer = (stroke, sw, fill) =>
  `<g fill="${fill}" stroke="${stroke}" stroke-width="${sw}" stroke-linecap="round" stroke-linejoin="round">${inner}</g>`;
graphics.push(["camera_sticker", svgDoc(320, 320, `
  <g transform="translate(163 166) rotate(-10) scale(10) translate(-12 -12)" opacity="0.28">
    ${camLayer("#000000", 6.5, "#000000")}
  </g>
  <g transform="translate(160 160) rotate(-10) scale(10) translate(-12 -12)">
    ${camLayer("#FFFFFF", 5.5, "#FFFFFF")}
    ${camLayer("#2B2B2B", 1.6, "#F6C1DC")}
  </g>`)]);
graphics.push(["sparkles_outline", fs.readFileSync(require.resolve("lucide-static/icons/sparkles.svg"), "utf8")
  .replace(/stroke="currentColor"/, 'stroke="#FFFFFF"').replace(/width="24"/, 'width="240"').replace(/height="24"/, 'height="240"')]);

// ---- write SVG + PNG ----
const browser = await chromium.launch();
const page = await browser.newPage({ deviceScaleFactor: 2 });
for (const [name, svg] of graphics) {
  fs.writeFileSync(path.join(out, `${name}.svg`), svg);
  await page.setContent(`<html><body style="margin:0;background:transparent">${svg}</body></html>`);
  await page.locator("svg").screenshot({ path: path.join(out, `${name}.png`), omitBackground: true });
}
await browser.close();
fs.copyFileSync(require.resolve("lucide-static/LICENSE"), path.join(out, "LICENSE-lucide.txt"));
console.log(`${graphics.length} graphics -> ${out}`);
