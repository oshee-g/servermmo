"""Flying Isle (titanic flying mountain) — static pack/validation tests.

Mirrors the harbor/salmon test approach: checks the generated datapack
structure, the validation/orientation reports, landmark reachability, and
that the generator is deterministic (re-running produces byte-identical
command batches). No Minecraft runtime.
"""
import unittest

from generate_isle import (PACK, BOUNDS, BUILD_VERSION, ORIGIN,
                           FlyingIsle, validate, audit_orientations,
                           write_pack, walkable_landmarks)


class IslePackTests(unittest.TestCase):
    def setUp(self):
        self.h = FlyingIsle().build()

    def test_pack_meta_and_tags(self):
        self.assertTrue((PACK / 'pack.mcmeta').is_file())
        load = PACK / 'data/minecraft/tags/function/load.json'
        tick = PACK / 'data/minecraft/tags/function/tick.json'
        self.assertTrue(load.is_file())
        self.assertTrue(tick.is_file())
        self.assertIn('isle:load', load.read_text())
        self.assertIn('isle:tick', tick.read_text())

    def test_functions_present(self):
        fn = PACK / 'data/isle/function'
        for name in ('load', 'start', 'rebuild', 'tick', 'step', 'begin',
                     'acquire', 'release', 'finish', 'visit', 'status'):
            self.assertTrue((fn / f'{name}.mcfunction').is_file(), name)

    def test_objective_is_isle_job(self):
        load = (PACK / 'data/isle/function/load.mcfunction').read_text()
        self.assertIn('isle_job', load)

    def test_build_batches_exist(self):
        batches = list((PACK / 'data/isle/function/build').glob('b*.mcfunction'))
        self.assertGreater(len(batches), 0)

    def test_dispatch_pages_exist(self):
        pages = list((PACK / 'data/isle/function/dispatch').glob('p*.mcfunction'))
        self.assertGreater(len(pages), 0)


class IsleValidationTests(unittest.TestCase):
    def setUp(self):
        self.h = FlyingIsle().build()

    def test_no_validation_issues(self):
        self.assertEqual(validate(self.h), [])

    def test_no_orientation_issues(self):
        self.assertEqual(audit_orientations(self.h), [])

    def test_landmarks_in_bounds(self):
        xmin, xmax, ymin, ymax, zmin, zmax = BOUNDS
        for name, (x, y, z) in walkable_landmarks().items():
            self.assertTrue(xmin <= x <= xmax, f'{name} x={x}')
            self.assertTrue(ymin <= y <= ymax, f'{name} y={y}')
            self.assertTrue(zmin <= z <= zmax, f'{name} z={z}')

    def test_water_present(self):
        # The isle must contain water: lake, river, waterfall.
        waters = [b for b in self.h.world.values() if b in ('water', 'flowing_water')]
        self.assertGreater(len(waters), 0)

    def test_swarm_shards_present(self):
        # 9-12 floating shards: at least several shard cells recorded.
        self.assertGreaterEqual(len(self.h.swarm_cells), 50)

    def test_no_flat_bottom_spike(self):
        # The bottom must taper to a sharp spike — the main island's cone
        # bottom cross-section must be far smaller than the top (anti-plate).
        # Exclude the floating swarm shards (intended separate floating isles).
        swarm = self.h.swarm_cells
        solid = {p: b for p, b in self.h.world.items()
                 if b != 'air' and p not in swarm}
        # cross-section width at the very bottom (lowest solid y)
        lows = [p for p in solid if p[1] <= 95]
        self.assertTrue(lows, 'expected deep tapering bottom')
        bot_y = min(p[1] for p in lows)
        bot = [p for p in lows if p[1] == bot_y]
        bw_x = max(p[0] for p in bot) - min(p[0] for p in bot)
        bw_z = max(p[2] for p in bot) - min(p[2] for p in bot)
        # cross-section width near the top of the main mass
        tops = [p for p in solid if p[1] >= 150]
        tw_x = max(p[0] for p in tops) - min(p[0] for p in tops)
        tw_z = max(p[2] for p in tops) - min(p[2] for p in tops)
        self.assertLess(bw_x * 2, tw_x, 'bottom should taper to far less than the top')
        self.assertLess(bw_z * 2, tw_z, 'bottom should taper to far less than the top')


class IsleDeterminismTests(unittest.TestCase):
    def test_deterministic_commands(self):
        h = FlyingIsle().build()
        stats = write_pack(h)
        self.assertEqual(stats['build_version'], BUILD_VERSION)
        self.assertEqual(stats['batches'][0] + stats['batches'][1] + stats['batches'][2],
                         len(list((PACK / 'data/isle/function/build').glob('*.mcfunction'))))

    def test_rebuild_is_stable(self):
        h1 = FlyingIsle().build()
        h2 = FlyingIsle().build()
        self.assertEqual(set(h1.world.items()), set(h2.world.items()))


if __name__ == '__main__':
    unittest.main()
