// The rules of the game, with no drawing, so test.mjs can play it without a browser.
export const W = 480, H = 270, BEE_X = 110;
const GRAVITY = 900, JUMP = 330, FLAP = 280, FLAPS = 1;
export const HALF = 9; // half the bee's body, for landing and collisions

export function newWorld(random = Math.random) {
  const world = { random, time: 0, distance: 0, speed: 130, pollen: 0, over: false, events: [],
    bee: { y: 150, vy: 0, flaps: FLAPS, on: null }, flowers: [], wasps: [], orbs: [], kind: 0 };
  world.flowers.push({ x: 60, y: 185, w: 230, kind: 0 });
  while (world.flowers.at(-1).x < W * 2) grow(world);
  return world;
}

function grow(world) {
  const { random } = world, last = world.flowers.at(-1);
  const hard = Math.min(1, world.distance / 9000);
  // Gaps grow with speed, and stay under what one jump covers (about 0.73 s in the air).
  const gap = world.speed * (0.3 + 0.2 * random() + 0.08 * hard);
  const y = Math.max(140, Math.min(215, last.y + (random() - 0.5) * 70));
  const flower = { x: last.x + last.w + gap, y, w: 74 + random() * 70 * (1 - hard * 0.5), kind: ++world.kind };
  world.flowers.push(flower);
  const roll = random();
  if (roll < 0.65) {
    for (let i = 0; i < 3; i++) world.orbs.push({ x: flower.x - gap / 2 + (i - 1) * 20, y: Math.min(last.y, y) - 52 - (i === 1 ? 9 : 0) });
  } else if (world.kind > 5 && !last.wasp) {
    // Room to land before the wasp, and never two in a row, so there is always a way through.
    flower.wasp = true;
    flower.w = Math.max(flower.w, world.speed * 0.8);
    world.wasps.push({ x: flower.x + flower.w * 0.7, y: y - 12, base: y - 12, phase: random() * 6 });
  }
}

export function jump(world) {
  const { bee } = world;
  if (world.over) return;
  if (bee.on) { bee.vy = -JUMP; bee.on = null; world.events.push("jump"); }
  else if (bee.flaps > 0) { bee.vy = -FLAP; bee.flaps--; world.events.push("flap"); }
}

// Letting go early makes a shorter hop.
export function release(world) {
  if (world.bee.vy < -140) world.bee.vy = -140;
}

export function step(world, dt) {
  if (world.over) return;
  const { bee } = world, move = world.speed * dt, before = bee.y;
  world.time += dt;
  world.distance += move;
  world.speed = 130 + Math.min(110, world.distance / 80);
  for (const list of [world.flowers, world.wasps, world.orbs]) for (const thing of list) thing.x -= move;

  if (bee.on && bee.on.x + bee.on.w < BEE_X - 4) bee.on = null;
  if (!bee.on) {
    bee.vy += GRAVITY * dt;
    bee.y += bee.vy * dt;
    for (const f of world.flowers) {
      const top = f.y - HALF;
      if (bee.vy >= 0 && before <= top + 4 && bee.y >= top && f.x < BEE_X + 8 && f.x + f.w > BEE_X - 8) {
        Object.assign(bee, { y: top, vy: 0, on: f, flaps: FLAPS });
        world.events.push("land");
        break;
      }
    }
  }
  for (const wasp of world.wasps) {
    wasp.y = wasp.base + Math.sin(world.time * 3 + wasp.phase) * 3;
    if (Math.abs(wasp.x - BEE_X) < 14 && Math.abs(wasp.y - bee.y) < 12) end(world, "A wasp got you");
  }
  world.orbs = world.orbs.filter((orb) => {
    if (Math.abs(orb.x - BEE_X) < 16 && Math.abs(orb.y - bee.y) < 17) { world.pollen++; world.events.push("pollen"); return false; }
    return orb.x > -20;
  });
  if (bee.y > H + 10) end(world, "You fell between the flowers");
  world.flowers = world.flowers.filter((f) => f.x + f.w > -30);
  world.wasps = world.wasps.filter((w) => w.x > -20);
  while (world.flowers.at(-1).x < W * 2) grow(world);
}

function end(world, why) {
  world.over = true;
  world.why = why;
  world.events.push("over");
}

export const score = (world) => Math.floor(world.distance / 10) + world.pollen * 10;

// Plays by looking ahead: finds presses that survive the next 1.7 seconds and makes the first one.
// Call it every SLICE seconds. Used by the test, and by index.html?demo.
export const SLICE = 0.1;

export function autopilot(world) {
  if (survives(world, 17, false)) return;
  jump(world);
}

function survives(world, slices, press) {
  const copy = structuredClone({ ...world, random: null, events: [] });
  copy.random = () => 0.5;
  if (press) jump(copy);
  for (let i = 0; i < 6; i++) step(copy, SLICE / 6);
  if (copy.over) return false;
  if (slices === 0) return true;
  return survives(copy, slices - 1, false) || ((copy.bee.on || copy.bee.flaps > 0) && survives(copy, slices - 1, true));
}
