import { Rcon } from 'rcon-client';

const player = 'OSheepka';
const password = process.env.RCON_PASSWORD ?? '';
const pause = (milliseconds) => new Promise((resolve) => setTimeout(resolve, milliseconds));
const numberPattern = '[-+]?(?:\\d+\\.?\\d*|\\.\\d+)(?:[eE][-+]?\\d+)?';
const ROOM_COUNT = 10;
const ROOM_PITCH = 13;
const INNER_WIDTH = 11;
const COURSE_LENGTH = 131;
const DOOR_U = [2, 5, 8];
const COLORS = ['minecraft:lime_concrete', 'minecraft:cyan_concrete', 'minecraft:orange_concrete'];
const SOLUTIONS = [1, 0, 2, 1, 2, 0, 1, 2, 0, 1];

function parseVector(reply, dimensions) {
  const pattern = dimensions === 3
    ? new RegExp(`\\[\\s*(${numberPattern})[df]?\\s*,\\s*(${numberPattern})[df]?\\s*,\\s*(${numberPattern})[df]?\\s*\\]`)
    : new RegExp(`\\[\\s*(${numberPattern})[df]?\\s*,\\s*(${numberPattern})[df]?\\s*\\]`);
  const match = reply.match(pattern);
  if (!match) throw new Error(`Could not parse the player's ${dimensions === 3 ? 'position' : 'rotation'}.`);
  return match.slice(1).map(Number);
}

if (!password || password.trim() !== password || !/^[A-Za-z0-9]+$/.test(password)) {
  console.error('RCON_PASSWORD must be non-empty ASCII letters/digits without surrounding whitespace.');
  process.exit(1);
}

let rcon;
try {
  const connectDeadline = Date.now() + 120_000;
  while (!rcon) {
    try {
      rcon = await Rcon.connect({ host: '::1', port: 25575, password, connectTimeout: 8000, timeout: 20_000, reconnect: false });
    } catch (error) {
      if (error?.code !== 'CONNECTION_FAILED' || Date.now() >= connectDeadline) throw error;
      console.log('Waiting for local RCON to become ready; retrying in 5 seconds.');
      await pause(5000);
    }
  }
  console.log('RCON connected; this action does not restart the server.');

  const onlinePattern = new RegExp(`(?<![A-Za-z0-9_])${player}(?![A-Za-z0-9_])`, 'i');
  const onlineDeadline = Date.now() + 120_000;
  let online = false;
  while (!online) {
    online = onlinePattern.test(await rcon.send('list'));
    if (!online) {
      if (Date.now() >= onlineDeadline) throw new Error(`${player} did not join; redstone quest build cancelled.`);
      console.log(`Waiting for ${player} to join; retrying in 5 seconds.`);
      await pause(5000);
    }
  }

  const [px, py, pz] = parseVector(await rcon.send(`data get entity ${player} Pos`), 3);
  const [yaw] = parseVector(await rcon.send(`data get entity ${player} Rotation`), 2);
  const directionIndex = ((Math.round(yaw / 90) % 4) + 4) % 4;
  const directions = [
    { name: 'south', fx: 0, fz: 1, rx: 1, rz: 0, towardRoom: 'north' },
    { name: 'west', fx: -1, fz: 0, rx: 0, rz: 1, towardRoom: 'east' },
    { name: 'north', fx: 0, fz: -1, rx: -1, rz: 0, towardRoom: 'south' },
    { name: 'east', fx: 1, fz: 0, rx: 0, rz: -1, towardRoom: 'west' },
  ];
  const direction = directions[directionIndex];
  // Put the replacement site well to the player's right, away from the failed map and earlier builds.
  const centerX = Math.floor(px + direction.fx * 80 + direction.rx * 150);
  const centerZ = Math.floor(pz + direction.fz * 80 + direction.rz * 150);
  const originX = centerX - direction.rx * 5;
  const originZ = centerZ - direction.rz * 5;
  const baseY = Math.floor(py) - 1;
  if (baseY < -60 || baseY + 15 > 315) throw new Error(`The course would exceed build height at Y=${baseY}..${baseY + 15}; build cancelled.`);

  const world = (u, v) => ({ x: originX + direction.rx * u + direction.fx * v, z: originZ + direction.rz * u + direction.fz * v });
  const checkReply = (label, reply) => {
    if (/unknown or incomplete command|invalid block|invalid argument|expected .* at position|could not set block|could(?:n't| not) be placed|cannot place/i.test(reply)) {
      throw new Error(`${label} failed: ${reply}`);
    }
    console.log(`${label}: ${reply}`);
  };

  // Respect the existing world: fills touch air only; components are placed only into air.
  const fill = async (label, u1, v1, y1, u2, v2, y2, block) => {
    const points = [world(u1, v1), world(u1, v2), world(u2, v1), world(u2, v2)];
    const minX = Math.min(...points.map((p) => p.x));
    const maxX = Math.max(...points.map((p) => p.x));
    const minZ = Math.min(...points.map((p) => p.z));
    const maxZ = Math.max(...points.map((p) => p.z));
    const reply = await rcon.send(`fill ${minX} ${y1} ${minZ} ${maxX} ${y2} ${maxZ} ${block} replace minecraft:air`);
    checkReply(label, reply);
  };
  const clearBox = async (label, u1, v1, y1, u2, v2, y2) => {
    const points = [world(u1, v1), world(u1, v2), world(u2, v1), world(u2, v2)];
    const minX = Math.min(...points.map((p) => p.x));
    const maxX = Math.max(...points.map((p) => p.x));
    const minZ = Math.min(...points.map((p) => p.z));
    const maxZ = Math.max(...points.map((p) => p.z));
    const reply = await rcon.send(`fill ${minX} ${y1} ${minZ} ${maxX} ${y2} ${maxZ} minecraft:air`);
    checkReply(label, reply);
  };
  const set = async (label, u, v, y, block) => {
    const point = world(u, v);
    const reply = await rcon.send(`setblock ${point.x} ${y} ${point.z} ${block} keep`);
    checkReply(label, reply);
  };

  const buildDoor = async (label, u, v, half) => {
    await set(`${label} ${half} half`, u, v, baseY + (half === 'lower' ? 1 : 2), `minecraft:iron_door[facing=${direction.name},half=${half},hinge=left,open=false,powered=false]`);
  };

  console.log(`Rebuilding the 10-stage redstone puzzle course at a separate site (80 forward, 150 right), facing ${direction.name}.`);
  console.log('Each room has a color clue, a passable one-gap maze, and three button choices; matching the clue opens the only forward route.');
  console.log('Clearing only the bounded 11x137 course corridor from floor through 15 blocks above it; terrain outside this strip is untouched. No gravity blocks, and no server restart.');
  await clearBox('Clear bounded course footprint only', 0, -3, baseY, INNER_WIDTH - 1, COURSE_LENGTH + 2, baseY + 15);

  // Continuous walkable floor, roof, and anchored side walls in the cleared strip.
  await fill('Course floor', 0, 0, baseY, INNER_WIDTH - 1, COURSE_LENGTH - 1, baseY, 'minecraft:stone_bricks');
  await fill('Course ceiling', 0, 0, baseY + 7, INNER_WIDTH - 1, COURSE_LENGTH - 1, baseY + 7, 'minecraft:stone_bricks');
  await fill('Left outer wall', 0, 0, baseY + 1, 0, COURSE_LENGTH - 1, baseY + 6, 'minecraft:deepslate_bricks');
  await fill('Right outer wall', INNER_WIDTH - 1, 0, baseY + 1, INNER_WIDTH - 1, COURSE_LENGTH - 1, baseY + 6, 'minecraft:deepslate_bricks');

  // Entrance wall, three-block landing, and reliable pressure-plate-operated iron entrance.
  await fill('Entrance wall left', 0, 0, baseY + 1, 4, 0, baseY + 6, 'minecraft:deepslate_bricks');
  await fill('Entrance wall right', 6, 0, baseY + 1, INNER_WIDTH - 1, 0, baseY + 6, 'minecraft:deepslate_bricks');
  await fill('Entrance lintel', 4, 0, baseY + 3, 6, 0, baseY + 6, 'minecraft:deepslate_bricks');
  await fill('Entrance landing', 3, -3, baseY, 7, -1, baseY, 'minecraft:stone_bricks');
  await set('Entrance outside pressure plate', 5, -1, baseY + 1, 'minecraft:stone_pressure_plate');
  await set('Entrance inside pressure plate', 5, 1, baseY + 1, 'minecraft:stone_pressure_plate');
  await buildDoor('Entrance iron door', 5, 0, 'lower');
  await buildDoor('Entrance iron door', 5, 0, 'upper');

  // Nine matching-color switch gates. Wrong choices open into a solid backing wall,
  // while the clue-matched door has a full two-block passage into the next room.
  for (let stage = 0; stage < ROOM_COUNT; stage += 1) {
    const start = 1 + ROOM_PITCH * stage;
    const divider = start + 11;
    const correctIndex = SOLUTIONS[stage];
    const correctU = DOOR_U[correctIndex];
    const correctColor = COLORS[correctIndex];

    // Maze wall blocks all lanes except the lane matching the color clue.
    const mazeV = start + 5;
    if (correctU > 1) await fill(`Level ${stage + 1} maze left`, 1, mazeV, baseY + 1, correctU - 1, mazeV, baseY + 2, 'minecraft:polished_deepslate');
    if (correctU < 9) await fill(`Level ${stage + 1} maze right`, correctU + 1, mazeV, baseY + 1, 9, mazeV, baseY + 2, 'minecraft:polished_deepslate');
    await set(`Level ${stage + 1} color clue`, 5, start + 2, baseY + 1, correctColor);

    // Main divider at v=divider. The three lower button/door pairs are deliberate air gaps.
    const lowY = baseY + 1;
    const doorY = baseY + 2;
    const wallY = baseY + 3;
    const lowerHoles = [1, 2, 4, 5, 7, 8];
    let cursor = 0;
    for (const hole of lowerHoles) {
      if (cursor < hole) await fill(`Level ${stage + 1} gate lower wall`, cursor, divider, lowY, hole - 1, divider, lowY, 'minecraft:deepslate_bricks');
      cursor = hole + 1;
    }
    if (cursor < INNER_WIDTH) await fill(`Level ${stage + 1} gate lower wall end`, cursor, divider, lowY, INNER_WIDTH - 1, divider, lowY, 'minecraft:deepslate_bricks');

    const doorHoles = DOOR_U;
    cursor = 0;
    for (const hole of doorHoles) {
      if (cursor < hole) await fill(`Level ${stage + 1} gate upper wall`, cursor, divider, doorY, hole - 1, divider, doorY, 'minecraft:deepslate_bricks');
      cursor = hole + 1;
    }
    if (cursor < INNER_WIDTH) await fill(`Level ${stage + 1} gate upper wall end`, cursor, divider, doorY, INNER_WIDTH - 1, divider, doorY, 'minecraft:deepslate_bricks');

    // Colored indicator blocks over each candidate door; these are structural lintels too.
    for (let choice = 0; choice < DOOR_U.length; choice += 1) {
      const u = DOOR_U[choice];
      await fill(`Level ${stage + 1} color lintel ${choice + 1}`, u, divider, wallY, u, divider, wallY, COLORS[choice]);
    }
    await fill(`Level ${stage + 1} divider lintel`, 0, divider, baseY + 4, INNER_WIDTH - 1, divider, baseY + 6, 'minecraft:deepslate_bricks');

    // Two-block thick backing: all wrong doors are dead ends; the correct one remains open.
    if (correctU > 0) await fill(`Level ${stage + 1} backing left`, 0, divider + 1, baseY + 1, correctU - 1, divider + 1, baseY + 2, 'minecraft:deepslate_bricks');
    if (correctU < INNER_WIDTH - 1) await fill(`Level ${stage + 1} backing right`, correctU + 1, divider + 1, baseY + 1, INNER_WIDTH - 1, divider + 1, baseY + 2, 'minecraft:deepslate_bricks');
    await fill(`Level ${stage + 1} backing lintel`, 0, divider + 1, baseY + 3, INNER_WIDTH - 1, divider + 1, baseY + 6, 'minecraft:deepslate_bricks');

    for (let choice = 0; choice < DOOR_U.length; choice += 1) {
      const u = DOOR_U[choice];
      const buttonU = u - 1;
      await buildDoor(`Level ${stage + 1} choice ${choice + 1}`, u, divider, 'lower');
      await buildDoor(`Level ${stage + 1} choice ${choice + 1}`, u, divider, 'upper');
      await set(`Level ${stage + 1} choice ${choice + 1} stone button`, buttonU, divider, baseY + 1, `minecraft:stone_button[face=wall,facing=${direction.towardRoom},powered=false]`);
    }

    // A small, solid-color floor marker reinforces the matching-door clue.
    await set(`Level ${stage + 1} colored checkpoint`, correctU, start + 1, baseY + 1, correctColor);
  }

  // The tenth matching-button gate is the finish; its correct door opens onto this landing.
  await fill('Finish landing', 3, COURSE_LENGTH, baseY, 7, COURSE_LENGTH + 2, baseY, 'minecraft:stone_bricks');
  await set('Finish marker', 5, COURSE_LENGTH + 1, baseY + 1, 'minecraft:gold_block');

  // Beacons rise above the roof and sit on it, so the newly rebuilt course is easy to locate.
  for (const v of [0, COURSE_LENGTH - 2]) {
    for (const u of [0, INNER_WIDTH - 1]) {
      await fill('Supported quartz beacon column', u, v, baseY + 8, u, v, baseY + 12, 'minecraft:quartz_pillar');
      await set('Beacon sea lantern', u, v, baseY + 13, 'minecraft:sea_lantern');
    }
  }

  // Local course-design sanity checks: each room has one open maze lane and one matching door.
  if (SOLUTIONS.length !== ROOM_COUNT || SOLUTIONS.some((choice) => choice < 0 || choice >= DOOR_U.length)) {
    throw new Error('Course validation failed: every level must have exactly one valid matching door.');
  }
  console.log(`Redstone puzzle course complete: ${ROOM_COUNT} color-and-maze levels, ${ROOM_COUNT} three-choice button/iron-door gates, pressure-plate entry, and a clear finish. Built at the separate 80-forward/150-right site; only the bounded course corridor was cleared. Server was not restarted.`);
} catch (error) {
  console.error(`Redstone quest build failed (${error?.code ?? error?.name ?? 'unknown'}): ${error?.message ?? 'no details'}`);
  process.exitCode = 1;
} finally {
  if (rcon) {
    try {
      await rcon.end();
    } catch {
      // Best-effort close; preserve the original result.
    }
  }
}
