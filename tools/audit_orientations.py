#!/usr/bin/env python3
"""Full orientation audit for every placed block (categorized, false-positive-aware).

For blocks carrying orientation-affecting block-state (facing/axis/type/half/
shape/face) we verify the rotation is correct in context:
  * facing-blocks (barrel/chest/furnace/...) do not stare into a solid wall or
    another solid block (the barrel-facing defect class)
  * logs' axis matches a real run along that axis; a log missing axis is only a
    defect if it is part of a HORIZONTAL run (vertical default axis=y is fine)
  * stairs/trapdoors/doors carry their facing/half (missing = default-rotation risk)
  * slabs carry type=top/bottom (missing = defaults to bottom in-game)
"""
import sys, json
from pathlib import Path
from collections import Counter, defaultdict
sys.path.insert(0, str(Path(__file__).resolve().parent))
from generate_harbor import Harbor, base, full_cube, full_top

FACING_DIR = {'north': (0, 1), 'south': (0, -1), 'east': (1, 0), 'west': (-1, 0)}
FACING_INTO_WALL = {'barrel', 'chest', 'furnace', 'blast_furnace', 'smoker',
                    'lectern', 'grindstone', 'crafter', 'trapped_chest', 'stonecutter'}
LOG_SUFFIX = '_log'


def parse_props(block):
    if '[' not in block:
        return block, {}
    name, rest = block.split('[', 1)
    props = {}
    for part in rest.rstrip(']').split(','):
        if '=' in part:
            k, v = part.split('=', 1)
            props[k] = v
    return name, props


def is_solid(block):
    return full_cube(block) or base(block) in {
        'stone_brick_wall', 'spruce_fence', 'dark_oak_fence', 'iron_bars',
        'glass_pane'}


def check_facing_into_wall(world, pos, name, props):
    facing = props.get('facing')
    if facing not in FACING_DIR or name not in FACING_INTO_WALL:
        return None
    dx, dz = FACING_DIR[facing]
    nb = world.get((pos[0] + dx, pos[1], pos[2] + dz), 'air')
    if is_solid(nb):
        return f'{name} faces into wall {pos} facing={facing} -> {nb}'
    return None


def check_logs(world, pos, name, props):
    if not name.endswith(LOG_SUFFIX):
        return None
    x, y, z = pos
    axis = props.get('axis')
    axis_steps = {'x': ((1, 0, 0), (-1, 0, 0)),
                  'y': ((0, 1, 0), (0, -1, 0)),
                  'z': ((0, 0, 1), (0, 0, -1))}
    def same_log(p):
        return p in world and base(world[p]) == name
    if axis:
        # A log with a declared axis must have at least one same-log neighbor
        # along THAT axis (a real run). Neighbors along other axes are corners
        # and are fine.
        if not any(same_log((x + s[0], y + s[1], z + s[2])) for s in axis_steps[axis]):
            # no neighbor along declared axis -> the axis is likely wrong
            others = [a for a in ('x', 'y', 'z') if a != axis
                      and any(same_log((x + s[0], y + s[1], z + s[2])) for s in axis_steps[a])]
            if others:
                return f'log axis mismatch {pos}: {name} axis={axis} but run along {others}'
    else:
        # missing axis -> defaults to y (vertical grain). Correct for vertical
        # posts/mullions. A real HORIZONTAL beam is a run of >=3 same-log blocks
        # along x/z with no vertical same-log neighbor (two adjacent vertical
        # mullions are a false positive).
        def run_len(axis):
            steps = axis_steps[axis]
            n = 1
            for s in steps:
                p = (x + s[0], y + s[1], z + s[2])
                while same_log(p):
                    n += 1
                    p = (p[0] + s[0], p[1] + s[1], p[2] + s[2])
            return n
        horiz = {a: run_len(a) for a in ('x', 'z') if run_len(a) >= 3}
        vert = same_log((x, y + 1, z)) or same_log((x, y - 1, z))
        if horiz and not vert:
            return f'log missing axis but horizontal beam {pos}: {name} run={horiz}'
    return None


def check_stairs(world, pos, name, props):
    if not name.endswith('_stairs'):
        return None
    if 'facing' not in props:
        return f'stairs missing facing (defaults) {pos}: {name}'
    return None


def check_slabs(world, pos, name, props):
    if not name.endswith('_slab'):
        return None
    if 'type' not in props:
        return f'slab missing type (defaults bottom) {pos}: {name}'
    return None


def check_trapdoors(world, pos, name, props):
    if not name.endswith('_trapdoor'):
        return None
    if 'facing' not in props:
        return f'trapdoor missing facing (defaults) {pos}: {name}'
    return None


def check_doors(world, pos, name, props):
    if not name.endswith('_door'):
        return None
    if 'half' not in props:
        return f'door missing half (defaults bottom) {pos}: {name}'
    if 'facing' not in props:
        return f'door missing facing (defaults) {pos}: {name}'
    return None


CHECKS = [check_facing_into_wall, check_logs, check_stairs, check_slabs,
          check_trapdoors, check_doors]


def slab_context_breakdown(world):
    """Classify no-type slabs by what sits above/below to judge default-bottom
    correctness: floor/walkable-roof slabs are fine as default bottom;
    ceiling/roof-underside skins likely need type=top."""
    from collections import Counter
    c = Counter()
    for pos, block in world.items():
        name, props = parse_props(block)
        if not name.endswith('_slab') or 'type' in props:
            continue
        x, y, z = pos
        above = world.get((x, y + 1, z), 'air')
        below = world.get((x, y - 1, z), 'air')
        u2 = world.get((x, y + 2, z), 'air')
        d2 = world.get((x, y - 2, z), 'air')
        if full_cube(below) and not full_cube(above):
            c['floor (solid below, air above) -> default bottom OK'] += 1
        elif full_cube(above) and full_cube(below):
            c['sandwiched (solid both) -> default bottom OK'] += 1
        elif full_cube(d2) and not full_cube(below):
            c['walkable roof (beam below) -> default bottom OK'] += 1
        elif full_cube(u2) and not full_cube(above):
            c['ceiling/roof underside (beam above) -> likely needs type=top'] += 1
        else:
            c['roof/awning skin (air both sides) -> review top/bottom'] += 1
    return dict(c)


def main():
    h = Harbor().build()
    world = h.world
    issues = []
    by_type = defaultdict(list)
    oriented = Counter()
    for pos, block in world.items():
        name, props = parse_props(block)
        if any(k in props for k in ('facing', 'axis', 'type', 'half', 'shape', 'face')):
            oriented[name] += 1
        for chk in CHECKS:
            r = chk(world, pos, name, props)
            if r:
                issues.append(r)
                by_type[chk.__name__].append(r)
    report = {'total_blocks': len(world),
              'orientation_blocks': sum(oriented.values()),
              'oriented_by_type': dict(oriented.most_common()),
              'issue_count': len(issues),
              'issues_by_check': {k: len(v) for k, v in by_type.items()},
              'slab_context_breakdown': slab_context_breakdown(world),
              'issues': issues}
    Path('orientation_audit.json').write_text(json.dumps(report, indent=2, ensure_ascii=False) + '\n')
    print(json.dumps({'total_blocks': len(world),
                      'orientation_blocks': sum(oriented.values()),
                      'issue_count': len(issues),
                      'issues_by_check': {k: len(v) for k, v in by_type.items()}},
                     indent=2))
    if issues:
        print(f'\n{len(issues)} orientation issues -> orientation_audit.json', file=sys.stderr)
        sys.exit(1)
    print('\nNo orientation issues found.', file=sys.stderr)


if __name__ == '__main__':
    main()
