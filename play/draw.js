// Pixel drawing for the game: everything is whole pixels on a 480 by 270 canvas.
import { W, H, BEE_X } from "./world.js";

const SKY = ["#1a1446", "#2a1a5a", "#45206b", "#6b2a74", "#973a76", "#c5506f", "#e8746a", "#f79c6d", "#fdc27d"];
const BLOOMS = [["#ffffff", "#d8d3f0"], ["#ff8fb8", "#d95c8f"], ["#b79cff", "#8867dd"], ["#8fe3ff", "#53b4dd"], ["#ffd2a8", "#eb9c6c"]];

function blob(ctx, cx, cy, rx, ry, color) {
  ctx.fillStyle = color;
  for (let y = -Math.ceil(ry); y <= ry; y++) {
    const half = Math.round(rx * Math.sqrt(Math.max(0, 1 - (y / ry) ** 2)));
    if (half) ctx.fillRect(Math.round(cx) - half, Math.round(cy) + y, half * 2, 1);
  }
}

function hills(ctx, offset, base, height, step, color) {
  ctx.fillStyle = color;
  for (let x = 0; x < W; x += 2) {
    const t = (x + offset) / step;
    const y = Math.round(base - height * (0.5 + 0.3 * Math.sin(t) + 0.2 * Math.sin(t * 2.3 + 1)));
    ctx.fillRect(x, y, 2, H - y);
  }
}

function sky(ctx, world) {
  const band = Math.ceil(200 / SKY.length);
  SKY.forEach((c, i) => {
    ctx.fillStyle = c;
    ctx.fillRect(0, i * band, W, H);
    // A broken line of pixels softens each band's edge.
    for (let x = i % 2 * 2; i && x < W; x += 4) ctx.fillRect(x, i * band - 1, 2, 1);
  });
  ctx.fillStyle = "#fff4dc";
  for (let i = 0; i < 40; i++) if ((i + Math.floor(world.time * 2)) % 9) ctx.fillRect((i * 197) % W, (i * 61) % 78, 1, 1);
  blob(ctx, 372, 118, 27, 27, "#ffe3a6");
  blob(ctx, 372, 118, 23, 23, "#fff3cf");
  hills(ctx, world.distance * 0.06, 188, 42, 62, "#8d3b74");
  hills(ctx, world.distance * 0.14, 212, 44, 44, "#5c2a68");
  hills(ctx, world.distance * 0.3, 240, 40, 30, "#351d55");
}

function flower(ctx, f) {
  const [petal, shade] = BLOOMS[f.kind % BLOOMS.length], left = Math.round(f.x), y = Math.round(f.y), w = Math.round(f.w);
  // Long blooms stand on several stems.
  const stems = Math.max(1, Math.round(w / 90));
  for (let i = 0; i < stems; i++) {
    const x = left + Math.round((w * (i + 0.5)) / stems);
    ctx.fillStyle = "#1d6b4f";
    ctx.fillRect(x - 3, y + 14, 6, H);
    ctx.fillStyle = "#2f9e68";
    ctx.fillRect(x - 3, y + 14, 3, H);
    blob(ctx, x + 11, y + 42, 10, 4, "#2f9e68");
    blob(ctx, x - 12, y + 58, 10, 4, "#1d6b4f");
  }
  const count = Math.max(4, Math.round(w / 15)), gap = (w - 16) / (count - 1);
  for (let i = 0; i < count; i++) blob(ctx, left + 8 + i * gap, y + 14, 8, 9, shade);
  for (let i = 0; i < count; i++) blob(ctx, left + 8 + i * gap, y + 7, 8, 7, petal);
  blob(ctx, left + w / 2, y + 10, w / 2 - 12, 5, "#d98a1f");
  blob(ctx, left + w / 2, y + 8, w / 2 - 13, 4, "#ffc93d");
}

// The same bee as art/build.py, drawn once per wing position.
const sprites = {};
function sprite(name, wings, stripe, coat, low) {
  if (sprites[name]) return sprites[name];
  const c = document.createElement("canvas");
  [c.width, c.height] = [30, 26];
  const g = c.getContext("2d"), dot = (x, y, color) => { g.fillStyle = color; g.fillRect(x, y, 1, 1); };
  for (let x = 0; x < 30; x++) for (let y = 0; y < 26; y++) {
    for (const [cx, cy, rx, ry] of wings) {
      const d = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2;
      if (d <= 1) dot(x, y, d > 0.62 ? "#7dd3fc" : "#e0f2fe");
    }
    const belly = ((x - 12) / 8.6) ** 2 + ((y - 16) / 5.6) ** 2, head = ((x - 22) / 4.4) ** 2 + ((y - 15) / 4.4) ** 2;
    if (head <= 1) dot(x, y, head > 0.72 ? stripe : coat);
    else if (belly <= 1) dot(x, y, belly > 0.8 || x % 6 < 2 ? stripe : y < 18 ? coat : low);
  }
  for (const [x, y] of [[23, 13], [24, 13], [23, 14], [24, 14]]) dot(x, y, "#0b0f19");
  dot(24, 13, "#ffffff");
  for (const [x, y] of [[23, 10], [24, 9], [25, 8], [26, 8], [2, 16], [1, 16]]) dot(x, y, "#2b1a12");
  return (sprites[name] = c);
}
const UP = [[10, 6, 3.6, 6], [16, 6, 3.2, 5.4]], DOWN = [[7, 10, 6, 3], [15, 9, 4, 3]];

function insect(ctx, x, y, up, wasp, tilt = 0) {
  const s = wasp ? sprite("wasp" + up, up ? UP : DOWN, "#2a0f1f", "#ff4d5e", "#c22a45") : sprite("bee" + up, up ? UP : DOWN, "#6b4423", "#fbbf24", "#d97706");
  ctx.save();
  ctx.translate(Math.round(x), Math.round(y));
  if (wasp) ctx.scale(-1, 1);
  ctx.rotate(tilt);
  ctx.drawImage(s, -15, -12);
  ctx.restore();
}

export function draw(ctx, world, sparks = []) {
  sky(ctx, world);
  for (const f of world.flowers) if (f.x < W + 20) flower(ctx, f);
  for (const orb of world.orbs) {
    const y = orb.y + Math.sin(world.time * 5 + orb.x / 30) * 2;
    blob(ctx, orb.x, y, 5, 5, "#d98a1f");
    blob(ctx, orb.x, y, 4, 4, "#ffe071");
    ctx.fillStyle = "#ffffff";
    ctx.fillRect(Math.round(orb.x) - 2, Math.round(y) - 2, 2, 2);
  }
  const beat = Math.floor(world.time * 18) % 2 === 0;
  for (const wasp of world.wasps) insect(ctx, wasp.x, wasp.y - 2, beat, true);
  for (const s of sparks) { ctx.fillStyle = s.color; ctx.fillRect(Math.round(s.x), Math.round(s.y), 2, 2); }
  const { bee } = world, hop = bee.on ? Math.abs(Math.sin(world.time * 14)) * 2 : 0;
  insect(ctx, BEE_X, bee.y - 3 - hop, beat, false, bee.on ? 0 : Math.max(-0.35, Math.min(0.5, bee.vy / 700)));
}
