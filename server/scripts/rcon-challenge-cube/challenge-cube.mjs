import { Rcon } from 'rcon-client';

const player = 'OSheepka';
const password = process.env.RCON_PASSWORD ?? '';
const pause = (milliseconds) => new Promise((resolve) => setTimeout(resolve, milliseconds));
const numberPattern = '[-+]?(?:\\d+\\.?\\d*|\\.\\d+)(?:[eE][-+]?\\d+)?';
const SIZE = 41;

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
      if (Date.now() >= onlineDeadline) throw new Error(`${player} did not join; cube build cancelled.`);
      console.log(`Waiting for ${player} to join; retrying in 5 seconds.`);
      await pause(5000);
    }
  }

  const [px, py, pz] = parseVector(await rcon.send(`data get entity ${player} Pos`), 3);
  const [yaw] = parseVector(await rcon.send(`data get entity ${player} Rotation`), 2);
  const directionIndex = ((Math.round(yaw / 90) % 4) + 4) % 4;
  const directions = [
    { name: 'south', fx: 0, fz: 1, rx: 1, rz: 0, side: 'east' },
    { name: 'west', fx: -1, fz: 0, rx: 0, rz: 1, side: 'south' },
    { name: 'north', fx: 0, fz: -1, rx: -1, rz: 0, side: 'west' },
    { name: 'east', fx: 1, fz: 0, rx: 0, rz: -1, side: 'north' },
  ];
  const direction = directions[directionIndex];
  const centerX = Math.floor(px + direction.fx * 90);
  const centerZ = Math.floor(pz + direction.fz * 90);
  const originX = centerX - direction.rx * 20;
  const originZ = centerZ - direction.rz * 20;
  const baseY = Math.floor(py) - 1;
  if (baseY < -60 || baseY + 40 > 315) throw new Error(`The 41-block cube would exceed build height at Y=${baseY}..${baseY + 40}; build cancelled.`);

  const world = (u, v) => ({ x: originX + direction.rx * u + direction.fx * v, z: originZ + direction.rz * u + direction.fz * v });
  const checkReply = (label, reply) => {
    if (/unknown or incomplete command|invalid block|invalid argument|expected .* at position|could not set block/i.test(reply)) {
      throw new Error(`${label} failed: ${reply}`);
    }
    console.log(`${label}: ${reply}`);
  };

  // This builder never clears terrain or replaces existing blocks: every fill uses replace minecraft:air.
  const fill = async (label, u1, v1, y1, u2, v2, y2, block) => {
    const points = [world(u1, v1), world(u1, v2), world(u2, v1), world(u2, v2)];
    const minX = Math.min(...points.map((p) => p.x));
    const maxX = Math.max(...points.map((p) => p.x));
    const minZ = Math.min(...points.map((p) => p.z));
    const maxZ = Math.max(...points.map((p) => p.z));
    const reply = await rcon.send(`fill ${minX} ${y1} ${minZ} ${maxX} ${y2} ${maxZ} ${block} replace minecraft:air`);
    checkReply(label, reply);
  };
  const set = async (label, u, v, y, block) => {
    const point = world(u, v);
    const reply = await rcon.send(`setblock ${point.x} ${y} ${point.z} ${block} keep`);
    checkReply(label, reply);
  };

  const floorYs = [baseY, baseY + 13, baseY + 26];
  const gateFacing = direction.name;
  const makeDoor = async (label, u, v, floorY, axis = 'u') => {
    const plates = axis === 'u' ? [[u - 1, v], [u + 1, v]] : [[u, v - 1], [u, v + 1]];
    await set(`${label} pressure plate A (solid support)`, plates[0][0], plates[0][1], floorY + 1, 'minecraft:stone_pressure_plate');
    await set(`${label} pressure plate B (solid support)`, plates[1][0], plates[1][1], floorY + 1, 'minecraft:stone_pressure_plate');
    await set(`${label} iron door lower`, u, v, floorY + 1, `minecraft:iron_door[facing=${gateFacing},half=lower,hinge=left,open=false,powered=false]`);
    await set(`${label} iron door upper`, u, v, floorY + 2, `minecraft:iron_door[facing=${gateFacing},half=upper,hinge=left,open=false,powered=false]`);
  };

  console.log(`Constructing 41x41x41 indoor challenge cube, 90 blocks ahead, facing ${direction.name}.`);
  console.log('Safety design: no sand/gravel or redstone dust; fills use replace air and setblock uses keep; platforms are solid, ladders touch the shell, and pressure plates sit on solid floors.');

  // Floors and ceiling. Existing blocks are deliberately preserved.
  await fill('Cube base floor', 0, 0, baseY, 40, 40, baseY, 'minecraft:polished_deepslate');
  await fill('Cube roof', 0, 0, baseY + 40, 40, 40, baseY + 40, 'minecraft:quartz_bricks');
  // Four full-height shell walls, leaving a one-block entrance opening in the front wall.
  await fill('Front shell left', 0, 0, baseY + 1, 19, 0, baseY + 39, 'minecraft:quartz_bricks');
  await fill('Front shell right', 21, 0, baseY + 1, 40, 0, baseY + 39, 'minecraft:quartz_bricks');
  await fill('Front doorway lintel', 19, 0, baseY + 3, 21, 0, baseY + 39, 'minecraft:quartz_bricks');
  await fill('Back shell', 0, 40, baseY + 1, 40, 40, baseY + 39, 'minecraft:quartz_bricks');
  await fill('Left shell', 0, 0, baseY + 1, 0, 40, baseY + 39, 'minecraft:quartz_bricks');
  await fill('Right shell', 40, 0, baseY + 1, 40, 40, baseY + 39, 'minecraft:quartz_bricks');

  // Exterior landing, then the only door at the shell entrance.
  await fill('Entrance approach landing', 18, -3, baseY, 22, -1, baseY, 'minecraft:stone_bricks');
  await set('Entrance outside pressure plate', 20, -1, baseY + 1, 'minecraft:stone_pressure_plate');
  await set('Entrance inside pressure plate', 20, 1, baseY + 1, 'minecraft:stone_pressure_plate');
  await set('Entrance iron door lower', 20, 0, baseY + 1, `minecraft:iron_door[facing=${gateFacing},half=lower,hinge=left,open=false,powered=false]`);
  await set('Entrance iron door upper', 20, 0, baseY + 2, `minecraft:iron_door[facing=${gateFacing},half=upper,hinge=left,open=false,powered=false]`);

  // Two stable upper levels. Keep a 3x3 open shaft by the supported wall ladder.
  for (let tier = 1; tier <= 2; tier += 1) {
    const y = floorYs[tier];
    await fill(`Tier ${tier + 1} deck west wall strip`, 0, 0, y, 0, 40, y, 'minecraft:stone_bricks');
    await fill(`Tier ${tier + 1} deck shaft front`, 1, 0, y, 3, 0, y, 'minecraft:stone_bricks');
    await fill(`Tier ${tier + 1} deck shaft back`, 1, 4, y, 3, 40, y, 'minecraft:stone_bricks');
    await fill(`Tier ${tier + 1} deck main platform`, 4, 0, y, 40, 40, y, 'minecraft:stone_bricks');
  }

  // The ladder's back is continuously supported by the left shell wall, including across deck openings.
  for (let y = baseY + 1; y <= baseY + 39; y += 1) {
    await set(`Wall-supported ladder Y=${y}`, 1, 1, y, `minecraft:ladder[facing=${direction.side}]`);
  }

  // Three puzzle floors: each level has two pressure-plate controlled iron-door gates,
  // then a supported precision-jump gauntlet with ice, honey, and slime landing blocks.
  for (let tier = 0; tier < 3; tier += 1) {
    const floorY = floorYs[tier];
    const top = floorY + 3;
    const material = tier === 0 ? 'minecraft:stone_bricks' : tier === 1 ? 'minecraft:polished_andesite' : 'minecraft:deepslate_bricks';

    // Gate A: cross the north-south divider at its center, using the plate on either side.
    await fill(`Tier ${tier + 1} divider A north`, 20, 4, floorY + 1, 20, 19, top, material);
    await fill(`Tier ${tier + 1} divider A south`, 20, 21, floorY + 1, 20, 36, top, material);
    await fill(`Tier ${tier + 1} divider A endcaps`, 20, 0, floorY + 1, 20, 3, top, material);
    await fill(`Tier ${tier + 1} divider A back endcap`, 20, 37, floorY + 1, 20, 40, top, material);
    await makeDoor(`Tier ${tier + 1} gate A`, 20, 20, floorY);

    // Gate B: another airlock with plates on the approach and exit sides.
    await fill(`Tier ${tier + 1} divider B west`, 4, 30, floorY + 1, 31, 30, top, material);
    await fill(`Tier ${tier + 1} divider B east`, 33, 30, floorY + 1, 36, 30, top, material);
    await fill(`Tier ${tier + 1} divider B near endcap`, 0, 30, floorY + 1, 3, 30, top, material);
    await fill(`Tier ${tier + 1} divider B far endcap`, 37, 30, floorY + 1, 40, 30, top, material);
    await makeDoor(`Tier ${tier + 1} gate B`, 32, 30, floorY, 'v');

    // All pads sit directly on the floor and remain fixed (no gravity blocks or floating pieces).
    const course = [
      [24, 20, 'minecraft:blue_ice'], [27, 20, 'minecraft:stone_bricks'],
      [30, 22, 'minecraft:honey_block'], [33, 22, 'minecraft:stone_bricks'],
      [36, 24, 'minecraft:slime_block'], [36, 27, 'minecraft:blue_ice'],
      [34, 29, 'minecraft:stone_bricks'], [32, 32, 'minecraft:honey_block'],
      [29, 34, 'minecraft:stone_bricks'], [26, 36, 'minecraft:slime_block'],
    ];
    for (let i = 0; i < course.length; i += 1) {
      const [u, v, block] = course[i];
      await fill(`Tier ${tier + 1} jump pad ${i + 1}`, u, v, floorY + 1, u, v, floorY + 1, block);
    }

    // Fixed stage marker and ceiling light, each set into solid architecture.
    await set(`Tier ${tier + 1} checkpoint marker`, 5, 5, floorY + 1, tier === 0 ? 'minecraft:cyan_concrete' : tier === 1 ? 'minecraft:yellow_concrete' : 'minecraft:purple_concrete');
    const light = world(38, 38);
    const lightReply = await rcon.send(`setblock ${light.x} ${floorY + 11} ${light.z} minecraft:sea_lantern keep`);
    checkReply(`Tier ${tier + 1} light`, lightReply);
  }

  // Corner columns and lamps are fixed into the shell; they also make the cube's footprint visible.
  for (const [u, v] of [[0, 0], [40, 0], [0, 40], [40, 40]]) {
    await fill('Corner quartz pillar', u, v, baseY + 1, u, v, baseY + 39, 'minecraft:quartz_pillar');
  }

  console.log('Cube complete: 41x41x41 shell, three indoor puzzle tiers, six automatic iron-door mechanisms, supported ladder, and three jump-pad routes. Existing terrain and non-air blocks were not removed or overwritten. Server was not restarted.');
} catch (error) {
  console.error(`Challenge cube build failed (${error?.code ?? error?.name ?? 'unknown'}): ${error?.message ?? 'no details'}`);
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
