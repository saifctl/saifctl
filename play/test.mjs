// node play/test.mjs: the course must stay beatable, and doing nothing must lose.
import assert from "node:assert";
import { newWorld, step, jump, autopilot, score } from "./world.js";

const seeded = (s) => () => ((s = (s * 16807) % 2147483647) / 2147483647);
const run = (seed, player) => {
  const world = newWorld(seeded(seed));
  for (let i = 0; !world.over && world.time < 75; i++) {
    if (i % 6 === 0) player(world);
    step(world, 1 / 60);
    world.events.length = 0;
  }
  return world;
};
const times = Array.from({ length: 24 }, (_, i) => run(i + 1, autopilot)).map((w) => w.time).sort((a, b) => a - b);
console.log("autopilot seconds: worst", times[0].toFixed(1), "median", times[12].toFixed(1), "best", times[23].toFixed(1));
assert(times[2] > 70, "a careful player should last at full speed");

const idle = run(3, () => {});
assert(idle.over && idle.time < 5, "standing still must lose");
const w = newWorld(seeded(1));
for (let i = 0; i < 60; i++) step(w, 1 / 60);
jump(w); jump(w); const vy = w.bee.vy; jump(w);
assert.equal(w.bee.vy, vy, "only one flap in the air");
assert(score(w) > 0);
console.log("ok");
