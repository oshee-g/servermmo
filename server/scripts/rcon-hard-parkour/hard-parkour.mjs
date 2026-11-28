import { Rcon } from 'rcon-client';

const player = 'OSheepka';
const password = process.env.RCON_PASSWORD ?? '';
const pause = (milliseconds) => new Promise((resolve) => setTimeout(resolve, milliseconds));
const numberPattern = '[-+]?(?:\\d+\\.?\\d*|\\.\\d+)(?:[eE][-+]?\\d+)?';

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
      if (Date.now() >= onlineDeadline) throw new Error(`${player} did not join; hard parkour build cancelled.`);
      console.log(`Waiting for ${player} to join; retrying in 5 seconds.`);
      await pause(5000);
    }
  }

  const [px, py, pz] = parseVector(await rcon.send(`data get entity ${player} Pos`), 3);
  const [yaw] = parseVector(await rcon.send(`data get entity ${player} Rotation`), 2);
  const directionIndex = ((Math.round(yaw / 90) % 4) + 4) % 4;
  const directions = [
    { name: 'south', fx: 0, fz: 1 },
    { name: 'west', fx: -1, fz: 0 },
    { name: 'north', fx: 0, fz: -1 },
    { name: 'east', fx: 1, fz: 0 },
  ];
  const direction = directions[directionIndex];
  const rx = -direction.fz;
  const rz = direction.fx;

  // Place a second 50x50 arena beside the medium course: 52 blocks right, 50 blocks forward.
  const originX = Math.floor(px + direction.fx * 50 + rx * 52);
  const originZ = Math.floor(pz + direction.fz * 50 + rz * 52);
  const baseY = Math.floor(py);
  const world = (u, v) => ({ x: originX + rx * u + direction.fx * v, z: originZ + rz * u + direction.fz * v });

  const checkReply = (label, reply) => {
    if (/unknown or incomplete command|invalid block|invalid argument|expected .* at position|could not set block/i.test(reply)) {
      throw new Error(`${label} failed: ${reply}`);
    }
    console.log(`${label}: ${reply}`);
  };
  const fill = async (label, u1, v1, y, u2, v2, block) => {
    const corners = [world(u1, v1), world(u1, v2), world(u2, v1), world(u2, v2)];
    const minX = Math.min(...corners.map((p) => p.x));
    const maxX = Math.max(...corners.map((p) => p.x));
    const minZ = Math.min(...corners.map((p) => p.z));
    const maxZ = Math.max(...corners.map((p) => p.z));
    const reply = await rcon.send(`fill ${minX} ${y} ${minZ} ${maxX} ${y} ${maxZ} ${block} replace minecraft:air`);
    checkReply(label, reply);
  };

  const route = [];
  const add = (u, v, height, kind = 'precision', size = 1) => {
    const previous = route.at(-1);
    if (previous) {
      if (Math.abs(previous.height - height) > 1) throw new Error('Course design check failed: a jump changes height by more than one block.');
      const distance = Math.abs(previous.u - u) + Math.abs(previous.v - v);
      const emptyBlocks = distance - Math.floor(previous.size / 2) - Math.floor(size / 2) - 1;
      if (emptyBlocks < 0 || emptyBlocks > 3) throw new Error(`Course design check failed: jump gap is ${emptyBlocks} blocks.`);
    }
    route.push({ u, v, height, kind, size });
  };

  // Lane 1: 1-block precision pads.
  [[5, 1], [9, 1], [13, 2], [17, 1], [21, 2], [25, 2], [29, 3], [33, 2], [37, 3], [41, 3], [45, 4]]
    .forEach(([v, h], i) => add(5, v, h, i === 0 ? 'start' : 'precision', i === 0 ? 3 : 1));
  add(9, 45, 4); add(13, 45, 4); add(15, 45, 4, 'checkpoint-cyan', 3);

  // Lane 2: slippery blue-ice landings.
  [[41, 3], [37, 4], [33, 3], [29, 4], [25, 3], [21, 3], [17, 2], [13, 3], [9, 2], [5, 1]]
    .forEach(([v, h]) => add(15, v, h, 'ice'));
  add(19, 5, 1); add(23, 5, 1); add(25, 5, 1, 'checkpoint-yellow', 3);

  // Lane 3: alternating slime bounce and honey slowdown blocks.
  [[9, 2], [13, 2], [17, 3], [21, 2], [25, 3], [29, 3], [33, 4], [37, 3], [41, 4], [45, 5]]
    .forEach(([v, h], i) => add(25, v, h, i % 4 === 1 ? 'slime' : i % 4 === 3 ? 'honey' : 'precision'));
  add(29, 45, 5); add(33, 45, 5); add(35, 45, 5, 'checkpoint-purple', 3);

  // Lane 4: thin, sticky honey pads mixed with normal jump tiles.
  [[41, 4], [37, 5], [33, 4], [29, 5], [25, 4], [21, 3], [17, 4], [13, 3], [9, 2], [5, 2]]
    .forEach(([v, h], i) => add(35, v, h, i % 3 === 1 ? 'honey' : 'precision'));
  add(39, 5, 2); add(43, 5, 2); add(45, 5, 2, 'checkpoint-orange', 3);

  // Lane 5: final precision run with ice and a few slime-bounce pads.
  [[9, 3], [13, 2], [17, 3], [21, 3], [25, 4], [29, 3], [33, 4], [37, 5], [41, 5], [45, 6]]
    .forEach(([v, h], i) => add(45, v, h, i === 9 ? 'finish' : i % 4 === 2 ? 'slime' : i % 4 === 0 ? 'ice' : 'precision', i === 9 ? 3 : 1));

  const materials = {
    start: 'minecraft:lime_concrete',
    precision: 'minecraft:polished_blackstone',
    ice: 'minecraft:blue_ice',
    slime: 'minecraft:slime_block',
    honey: 'minecraft:honey_block',
    'checkpoint-cyan': 'minecraft:cyan_concrete',
    'checkpoint-yellow': 'minecraft:yellow_concrete',
    'checkpoint-purple': 'minecraft:purple_concrete',
    'checkpoint-orange': 'minecraft:orange_concrete',
    finish: 'minecraft:gold_block',
  };

  console.log(`Building a very hard 50x50 parkour arena beside the medium course, facing ${direction.name}.`);
  console.log('Features: one-block precision pads, three-empty-block jumps, blue ice, slime bounce, honey slowdown, and colored checkpoints.');
  console.log('Passability checks passed: no gap exceeds three empty blocks and no landing is more than one block higher than the previous platform. Existing terrain is not replaced.');

  for (const [u, v] of [[0, 0], [49, 0], [0, 49], [49, 49]]) {
    const point = world(u, v);
    const beacon = await rcon.send(`fill ${point.x} ${baseY + 1} ${point.z} ${point.x} ${baseY + 3} ${point.z} minecraft:quartz_pillar[axis=y] replace minecraft:air`);
    checkReply('Arena boundary beacon', beacon);
    const light = await rcon.send(`setblock ${point.x} ${baseY + 4} ${point.z} minecraft:sea_lantern keep`);
    checkReply('Arena beacon light', light);
  }

  for (let index = 0; index < route.length; index += 1) {
    const { u, v, height, kind, size } = route[index];
    const y = baseY + height - 1;
    const radius = Math.floor(size / 2);
    const center = world(u, v);
    await fill(`Platform ${index + 1}/${route.length} (${kind})`, u - radius, v - radius, y, u + radius, v + radius, materials[kind]);
    if (size > 1) {
      const marker = kind === 'finish' ? 'minecraft:emerald_block' : 'minecraft:sea_lantern';
      const reply = await rcon.send(`setblock ${center.x} ${y} ${center.z} ${marker}`);
      checkReply('Checkpoint marker', reply);
    }
  }

  console.log(`Very hard trick course complete: ${route.length} connected platforms within 50x50 bounds. Server was not restarted.`);
} catch (error) {
  console.error(`Hard parkour build failed (${error?.code ?? error?.name ?? 'unknown'}): ${error?.message ?? 'no details'}`);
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
