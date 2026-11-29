import { Rcon } from 'rcon-client';

const player = 'OSheepka';
const password = process.env.RCON_PASSWORD ?? '';
const pause = (milliseconds) => new Promise((resolve) => setTimeout(resolve, milliseconds));
const numberPattern = '[-+]?(?:\\d+\\.?\\d*|\\.\\d+)(?:[eE][-+]?\\d+)?';
const ISLAND_CENTER_V = 23;
const RADIUS_U = 15;
const RADIUS_V = 13;
const CLIFF_DEPTH = 14;
const STAIR_HEIGHT = 40;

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
  console.log('RCON connected; the server will not be restarted.');

  const onlinePattern = new RegExp(`(?<![A-Za-z0-9_])${player}(?![A-Za-z0-9_])`, 'i');
  const onlineDeadline = Date.now() + 120_000;
  let online = false;
  while (!online) {
    online = onlinePattern.test(await rcon.send('list'));
    if (!online) {
      if (Date.now() >= onlineDeadline) throw new Error(`${player} did not join; island build cancelled.`);
      console.log(`Waiting for ${player} to join; retrying in 5 seconds.`);
      await pause(5000);
    }
  }

  const [px, py, pz] = parseVector(await rcon.send(`data get entity ${player} Pos`), 3);
  const [yaw] = parseVector(await rcon.send(`data get entity ${player} Rotation`), 2);
  const directionIndex = ((Math.round(yaw / 90) % 4) + 4) % 4;
  const directions = [
    { name: 'south', fx: 0, fz: 1, rightName: 'east', rx: 1, rz: 0 },
    { name: 'west', fx: -1, fz: 0, rightName: 'south', rx: 0, rz: 1 },
    { name: 'north', fx: 0, fz: -1, rightName: 'west', rx: -1, rz: 0 },
    { name: 'east', fx: 1, fz: 0, rightName: 'north', rx: 0, rz: -1 },
  ];
  const facing = directions[directionIndex];
  // Use the player's right-hand side to keep the island clear of the course directly ahead.
  const fX = facing.rx;
  const fZ = facing.rz;
  const rX = -fZ;
  const rZ = fX;
  const localUForward = facing.name;
  const localUBackward = facing.name === 'south' ? 'north' : facing.name === 'north' ? 'south' : facing.name === 'east' ? 'west' : 'east';
  const localVForward = facing.rightName;
  const localVBackward = facing.name === 'south' ? 'west' : facing.name === 'north' ? 'east' : facing.name === 'east' ? 'south' : 'north';
  const anchorX = Math.floor(px);
  const anchorZ = Math.floor(pz);
  const baseY = Math.floor(py) - 1;
  const topY = baseY + STAIR_HEIGHT;
  if (baseY < -60 || topY + 12 > 315) throw new Error(`Island would exceed build height at Y=${baseY}..${topY + 12}; build cancelled.`);

  // Local coordinates: v=10 is the island's front rim, exactly ten blocks to the player's right.
  const world = (u, v) => ({ x: anchorX + rX * u + fX * v, z: anchorZ + rZ * u + fZ * v });
  const checkReply = (label, reply) => {
    if (/unknown or incomplete command|invalid block|invalid argument|expected .* at position|could not set block|could(?:n't| not) be placed|cannot place|unable to summon/i.test(reply)) {
      throw new Error(`${label} failed: ${reply}`);
    }
    console.log(`${label}: ${reply}`);
  };
  const fillRect = async (label, u1, v1, y1, u2, v2, y2, block, filter = 'minecraft:air') => {
    const points = [world(u1, v1), world(u1, v2), world(u2, v1), world(u2, v2)];
    const minX = Math.min(...points.map((p) => p.x));
    const maxX = Math.max(...points.map((p) => p.x));
    const minZ = Math.min(...points.map((p) => p.z));
    const maxZ = Math.max(...points.map((p) => p.z));
    const reply = await rcon.send(`fill ${minX} ${y1} ${minZ} ${maxX} ${y2} ${maxZ} ${block} replace ${filter}`);
    checkReply(label, reply);
  };
  const setKeep = async (label, u, v, y, block) => {
    const point = world(u, v);
    const reply = await rcon.send(`setblock ${point.x} ${y} ${point.z} ${block} keep`);
    checkReply(label, reply);
  };
  const setReplace = async (label, u, v, y, block) => {
    const point = world(u, v);
    const reply = await rcon.send(`setblock ${point.x} ${y} ${point.z} ${block} replace`);
    checkReply(label, reply);
  };
  const clearBlock = async (label, u, v, y) => {
    const point = world(u, v);
    const reply = await rcon.send(`fill ${point.x} ${y} ${point.z} ${point.x} ${y} ${point.z} minecraft:air`);
    if (/unknown or incomplete command|invalid block|invalid argument|expected .* at position/i.test(reply)) {
      throw new Error(`${label} failed: ${reply}`);
    }
  };
  const summonNamed = async (entity, u, v, y, name, color = 'aqua', extra = '') => {
    const point = world(u, v);
    const customName = JSON.stringify(JSON.stringify({ text: name, color }));
    const reply = await rcon.send(`summon minecraft:${entity} ${point.x + 0.5} ${y} ${point.z + 0.5} {CustomName:${customName},CustomNameVisible:1b,PersistenceRequired:1b${extra}}`);
    checkReply(`Name-tagged ${entity} ${name}`, reply);
  };

  const centerV = ISLAND_CENTER_V;
  const surfaceY = topY;
  console.log(`Building a snowy floating island to the player's right; its nearest rim is 10 blocks away. Island axis: ${localVForward}.`);
  console.log('Island plan: solid tapered stone underside, snow-block top, spruce cabin, frozen pond, igloo, crystal spires, fenced edge, and visible name-tagged snow mobs.');
  console.log('All structural blocks are non-gravity blocks or supported decorations; the spiral stair is a fixed stone-stair structure. Existing ground outside the small stair approach is untouched.');

  // Elliptical, fully solid underside. Each row is an air-only fill, so terrain/builds outside the island volume remain untouched.
  for (let depth = 0; depth <= CLIFF_DEPTH; depth += 1) {
    const scale = Math.sqrt(Math.max(0, 1 - (depth / CLIFF_DEPTH) ** 2));
    const radiusU = Math.floor(RADIUS_U * scale);
    const radiusV = Math.floor(RADIUS_V * scale);
    const y = surfaceY - 1 - depth;
    const material = depth < 2 ? 'minecraft:stone' : depth < 6 ? 'minecraft:andesite' : depth < 10 ? 'minecraft:deepslate' : 'minecraft:deepslate_bricks';
    for (let dv = -radiusV; dv <= radiusV; dv += 1) {
      const rowScale = radiusV === 0 ? 0 : Math.sqrt(Math.max(0, 1 - (dv / radiusV) ** 2));
      const extent = Math.floor(radiusU * rowScale);
      await fillRect(`Rock underside layer ${depth + 1}, strip ${dv + radiusV + 1}`, -extent, centerV + dv, y, extent, centerV + dv, y, material);
    }
  }

  // Snowy top, with a deliberately open stair exit at the front tip.
  for (let dv = -RADIUS_V; dv <= RADIUS_V; dv += 1) {
    const extent = Math.floor(RADIUS_U * Math.sqrt(Math.max(0, 1 - (dv / RADIUS_V) ** 2)));
    const v = centerV + dv;
    if (v === 10) {
      if (extent > 0) await fillRect('Snow surface left of stair exit', -extent, v, surfaceY, -1, v, surfaceY, 'minecraft:snow_block');
      if (extent > 0) await fillRect('Snow surface right of stair exit', 1, v, surfaceY, extent, v, surfaceY, 'minecraft:snow_block');
    } else {
      await fillRect(`Snow surface strip ${dv + RADIUS_V + 1}`, -extent, v, surfaceY, extent, v, surfaceY, 'minecraft:snow_block');
    }
  }

  // A full spiral ring of anchored stone stairs: 40 rising steps, four circuits around a 3x3 footprint.
  // Clear only the exact stair/head-clearance cells so the climb cannot run through tree leaves or rock.
  const ring = [
    [0, 10], [1, 10], [1, 11], [1, 12], [0, 12], [-1, 12], [-1, 11], [-1, 10],
  ];
  for (let step = 1; step <= STAIR_HEIGHT; step += 1) {
    const [u, v] = ring[step % ring.length];
    await clearBlock('Clear spiral stair block', u, v, baseY + step);
    await clearBlock('Clear spiral stair headroom', u, v, baseY + step + 1);
    await clearBlock('Clear spiral stair upper headroom', u, v, baseY + step + 2);
    await fillRect('Solid stair support', u, v, baseY + step - 1, u, v, baseY + step - 1, 'minecraft:stone_bricks');
    const previous = step === 1 ? [0, 10] : ring[(step - 1) % ring.length];
    const du = u - previous[0];
    const dv = v - previous[1];
    const stairFacing = du > 0 ? localUForward : du < 0 ? localUBackward : dv > 0 ? localVForward : localVBackward;
    await setKeep(`Spiral stone stair ${step}/${STAIR_HEIGHT}`, u, v, baseY + step, `minecraft:stone_brick_stairs[facing=${stairFacing},half=bottom,shape=straight,waterlogged=false]`);
  }

  // A 3-block-high spruce-fence safety rail traces the island rim, with a single closable entry gate.
  const railCells = new Set();
  for (let dv = -RADIUS_V; dv <= RADIUS_V; dv += 1) {
    const extent = Math.floor(RADIUS_U * Math.sqrt(Math.max(0, 1 - (dv / RADIUS_V) ** 2)));
    for (const u of new Set([-extent, extent])) {
      if (centerV + dv === 10 && Math.abs(u) <= 1) continue;
      railCells.add(`${u},${centerV + dv}`);
    }
  }
  for (let du = -RADIUS_U; du <= RADIUS_U; du += 1) {
    const extentV = Math.floor(RADIUS_V * Math.sqrt(Math.max(0, 1 - (du / RADIUS_U) ** 2)));
    for (const v of new Set([centerV - extentV, centerV + extentV])) {
      if (v === 10 && Math.abs(du) <= 1) continue;
      railCells.add(`${du},${v}`);
    }
  }
  for (const cell of railCells) {
    const [u, v] = cell.split(',').map(Number);
    await setKeep('Island edge lower fence', u, v, surfaceY + 1, 'minecraft:spruce_fence');
    await setKeep('Island edge upper fence', u, v, surfaceY + 2, 'minecraft:spruce_fence');
  }
  await setKeep('Closable island entry gate', 0, 12, surfaceY + 1, `minecraft:spruce_fence_gate[facing=${localVForward},in_wall=false,open=false,powered=false]`);

  // Cabin floor and sturdy spruce-log frame.
  const houseV = centerV;
  await fillRect('Cabin raised plank floor', -4, houseV - 3, surfaceY + 1, 4, houseV + 3, surfaceY + 1, 'minecraft:spruce_planks');
  for (const u of [-4, 4]) {
    for (const v of [houseV - 3, houseV + 3]) {
      await fillRect('Cabin corner log post', u, v, surfaceY + 2, u, v, surfaceY + 5, 'minecraft:spruce_log[axis=y]');
    }
  }
  // Front wall with an entrance; its iron-free spruce door is supported by the cabin floor.
  await fillRect('Cabin front wall left', -3, houseV - 3, surfaceY + 2, -1, houseV - 3, surfaceY + 5, 'minecraft:spruce_planks');
  await fillRect('Cabin front wall right', 1, houseV - 3, surfaceY + 2, 3, houseV - 3, surfaceY + 5, 'minecraft:spruce_planks');
  await fillRect('Cabin front door lintel', -1, houseV - 3, surfaceY + 4, 1, houseV - 3, surfaceY + 5, 'minecraft:spruce_planks');
  await fillRect('Cabin rear wall', -3, houseV + 3, surfaceY + 2, 3, houseV + 3, surfaceY + 5, 'minecraft:spruce_planks');
  // Side walls, with two-block glass windows set into the framed openings.
  for (const u of [-4, 4]) {
    await fillRect('Cabin side wall front segment', u, houseV - 2, surfaceY + 2, u, houseV - 1, surfaceY + 5, 'minecraft:spruce_planks');
    await fillRect('Cabin side window sill', u, houseV, surfaceY + 2, u, houseV, surfaceY + 2, 'minecraft:spruce_planks');
    await fillRect('Cabin side window lintel', u, houseV, surfaceY + 5, u, houseV, surfaceY + 5, 'minecraft:spruce_planks');
    await setKeep('Cabin side window lower glass', u, houseV, surfaceY + 3, 'minecraft:glass_pane');
    await setKeep('Cabin side window upper glass', u, houseV, surfaceY + 4, 'minecraft:glass_pane');
    await fillRect('Cabin side wall rear segment', u, houseV + 1, surfaceY + 2, u, houseV + 2, surfaceY + 5, 'minecraft:spruce_planks');
  }
  await fillRect('Cabin overhanging spruce roof', -5, houseV - 4, surfaceY + 6, 5, houseV + 4, surfaceY + 6, 'minecraft:spruce_planks');
  await fillRect('Cabin snow roof', -4, houseV - 3, surfaceY + 7, 4, houseV + 3, surfaceY + 7, 'minecraft:snow_block');
  await setKeep('Cabin entrance door lower', 0, houseV - 3, surfaceY + 2, `minecraft:spruce_door[facing=${localVBackward},half=lower,hinge=left,open=false,powered=false]`);
  await setKeep('Cabin entrance door upper', 0, houseV - 3, surfaceY + 3, `minecraft:spruce_door[facing=${localVBackward},half=upper,hinge=left,open=false,powered=false]`);
  await setKeep('Cabin entrance step', 0, houseV - 4, surfaceY + 1, `minecraft:spruce_stairs[facing=${localVForward},half=bottom,shape=straight,waterlogged=false]`);
  await setKeep('Cabin hanging lantern', 0, houseV, surfaceY + 5, 'minecraft:lantern[hanging=true]');
  await setKeep('Cabin crafting table', -2, houseV + 1, surfaceY + 2, 'minecraft:crafting_table');
  await setKeep('Cabin furnace', 2, houseV + 1, surfaceY + 2, 'minecraft:furnace[facing=north,lit=false]');
  await setKeep('Cabin chest', 2, houseV + 2, surfaceY + 2, 'minecraft:chest[facing=north,type=single,waterlogged=false]');

  // Frozen pond inset into the snow cap; packed/blue ice are solid, non-flowing blocks.
  for (let u = -10; u <= -6; u += 1) {
    for (let v = houseV - 2; v <= houseV + 2; v += 1) {
      await setReplace('Inset blue-ice pond', u, v, surfaceY, 'minecraft:blue_ice');
    }
  }
  // Snow banks around the pond and soft snow patches across the remaining walkable surface.
  for (const [u, v, layers] of [
    [-11, houseV - 3, 2], [-11, houseV + 3, 3], [-5, houseV - 3, 2], [-5, houseV + 3, 4],
    [7, 18, 2], [9, 20, 3], [-9, 20, 2], [12, 25, 2], [-12, 26, 3],
  ]) {
    await setKeep('Snow drift layer', u, v, surfaceY + 1, `minecraft:snow[layers=${layers}]`);
  }

  // A compact igloo, anchored to the top cap, with a clear entrance.
  const iglooU = 10;
  const iglooV = 25;
  await fillRect('Igloo snow floor', iglooU - 2, iglooV - 2, surfaceY + 1, iglooU + 2, iglooV + 2, surfaceY + 1, 'minecraft:snow_block');
  await fillRect('Igloo left wall', iglooU - 2, iglooV - 2, surfaceY + 2, iglooU - 2, iglooV + 2, surfaceY + 4, 'minecraft:snow_block');
  await fillRect('Igloo right wall', iglooU + 2, iglooV - 2, surfaceY + 2, iglooU + 2, iglooV + 2, surfaceY + 4, 'minecraft:snow_block');
  await fillRect('Igloo back wall', iglooU - 1, iglooV + 2, surfaceY + 2, iglooU + 1, iglooV + 4, surfaceY + 4, 'minecraft:snow_block');
  await fillRect('Igloo front wall left', iglooU - 2, iglooV - 2, surfaceY + 2, iglooU - 1, iglooV - 2, surfaceY + 4, 'minecraft:snow_block');
  await fillRect('Igloo front wall right', iglooU + 1, iglooV - 2, surfaceY + 2, iglooU + 2, iglooV - 2, surfaceY + 4, 'minecraft:snow_block');
  await fillRect('Igloo roof', iglooU - 2, iglooV - 2, surfaceY + 5, iglooU + 2, iglooV + 4, surfaceY + 5, 'minecraft:snow_block');
  await fillRect('Igloo doorway lintel', iglooU, iglooV - 2, surfaceY + 4, iglooU, iglooV - 2, surfaceY + 4, 'minecraft:snow_block');

  // Two persistent spruce trees, rooted into the solid snow cap; leaves are marked persistent.
  for (const [u, v, height] of [[-11, houseV + 5, 6], [12, houseV - 5, 5], [-7, houseV - 7, 5]]) {
    for (let h = 1; h <= height; h += 1) await setKeep('Spruce trunk log', u, v, surfaceY + h, 'minecraft:spruce_log[axis=y]');
    for (let dy = height - 2; dy <= height + 1; dy += 1) {
      const radius = dy >= height ? 1 : 2;
      for (let du = -radius; du <= radius; du += 1) {
        for (let dv = -radius; dv <= radius; dv += 1) {
          if ((du === 0 && dv === 0 && dy <= height) || (Math.abs(du) === radius && Math.abs(dv) === radius && dy < height)) continue;
          await setKeep('Persistent spruce leaf', u + du, v + dv, surfaceY + dy, 'minecraft:spruce_leaves[distance=1,persistent=true]');
        }
      }
    }
  }

  // Two ice spires and a stone chimney add height without gravity-affected blocks.
  for (const [u, v, height] of [[13, houseV + 1, 8], [-13, houseV - 1, 6]]) {
    for (let h = 1; h <= height; h += 1) {
      const block = h > height - 2 ? 'minecraft:blue_ice' : 'minecraft:packed_ice';
      await setKeep('Packed-ice crystal spire', u, v, surfaceY + h, block);
    }
  }
  for (let y = surfaceY + 1; y <= surfaceY + 8; y += 1) await setKeep('Stone cabin chimney', 6, houseV + 2, y, 'minecraft:stone_bricks');
  await setKeep('Chimney lantern', 6, houseV + 2, surfaceY + 9, 'minecraft:lantern');

  // Name tags are visible above the entities; names and persistence survive chunk unloads.
  await summonNamed('snow_golem', -2, houseV - 5, surfaceY + 1, 'Снежок', 'aqua');
  await summonNamed('snow_golem', 2, houseV - 5, surfaceY + 1, 'Пломбир', 'white');
  await summonNamed('snow_golem', 0, houseV + 6, surfaceY + 1, 'Метель', 'light_purple');
  await summonNamed('polar_bear', -8, houseV + 2, surfaceY + 1, 'Умка', 'white');
  await summonNamed('polar_bear', 8, houseV + 3, surfaceY + 1, 'Север', 'gray');
  await summonNamed('goat', 10, houseV - 1, surfaceY + 1, 'Козлик', 'gold');

  // Give the finished location a local snowy-slope biome where supported by this Paper build.
  const biomeCorners = [world(-RADIUS_U, centerV - RADIUS_V), world(RADIUS_U, centerV + RADIUS_V)];
  const minX = Math.min(...biomeCorners.map((p) => p.x));
  const maxX = Math.max(...biomeCorners.map((p) => p.x));
  const minZ = Math.min(...biomeCorners.map((p) => p.z));
  const maxZ = Math.max(...biomeCorners.map((p) => p.z));
  const biomeReply = await rcon.send(`fillbiome ${minX} ${topY - CLIFF_DEPTH} ${minZ} ${maxX} ${topY + 10} ${maxZ} minecraft:snowy_slopes`);
  if (/unknown or incomplete command|invalid biome|invalid argument/i.test(biomeReply)) {
    console.log(`Optional biome command not available; physical snow blocks remain: ${biomeReply}`);
  } else {
    console.log(`Local snowy-slope biome: ${biomeReply}`);
  }

  console.log('Snow island complete: nearest edge is 10 blocks to the right, with a 40-step spiral access stair, named snow golems, polar bears, goat, cabin, igloo, frozen pond, spruce trees, and ice spires. Server was not restarted.');
} catch (error) {
  console.error(`Snow island build failed (${error?.code ?? error?.name ?? 'unknown'}): ${error?.message ?? 'no details'}`);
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
