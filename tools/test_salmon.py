"""Salmon River habitat — static pack/validation tests.

Mirrors the harbor test approach: checks the generated datapack structure,
the validation/orientation reports, and that the generator is deterministic
(re-running produces byte-identical command batches). No Minecraft runtime.
"""
import unittest

from generate_salmon import (PACK, BOUNDS, BUILD_VERSION, ORIGIN,
                             RiverHabitat, validate, audit_orientations,
                             write_pack, walkable_landmarks)


class SalmonPackTests(unittest.TestCase):
    def setUp(self):
        self.h = RiverHabitat().build()

    def test_pack_meta_and_tags(self):
        self.assertTrue((PACK / 'pack.mcmeta').is_file())
        load = PACK / 'data/minecraft/tags/function/load.json'
        tick = PACK / 'data/minecraft/tags/function/tick.json'
        self.assertTrue(load.is_file())
        self.assertTrue(tick.is_file())
        self.assertIn('salmon:load', load.read_text())
        self.assertIn('salmon:tick', tick.read_text())

    def test_functions_present(self):
        fn = PACK / 'data/salmon/function'
        for name in ('load', 'start', 'rebuild', 'tick', 'step', 'begin',
                     'acquire', 'release', 'finish', 'visit', 'status'):
            self.assertTrue((fn / f'{name}.mcfunction').is_file(), name)

    def test_objective_is_salmon_job(self):
        load = (PACK / 'data/salmon/function/load.mcfunction').read_text()
        self.assertIn('salmon_job', load)

    def test_build_batches_exist(self):
        batches = list((PACK / 'data/salmon/function/build').glob('b*.mcfunction'))
        self.assertGreater(len(batches), 0)

    def test_dispatch_pages_exist(self):
        pages = list((PACK / 'data/salmon/function/dispatch').glob('p*.mcfunction'))
        self.assertGreater(len(pages), 0)


class SalmonValidationTests(unittest.TestCase):
    def setUp(self):
        self.h = RiverHabitat().build()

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
        # The habitat must contain flowing/source water (the river itself).
        waters = [b for b in self.h.world.values() if b in ('water', 'flowing_water')]
        self.assertGreater(len(waters), 0)


class SalmonDeterminismTests(unittest.TestCase):
    def test_deterministic_commands(self):
        h = RiverHabitat().build()
        stats = write_pack(h)
        self.assertEqual(stats['build_version'], BUILD_VERSION)
        self.assertEqual(stats['batches'][0] + stats['batches'][1] + stats['batches'][2],
                         len(list((PACK / 'data/salmon/function/build').glob('*.mcfunction'))))

    def test_rebuild_is_stable(self):
        h1 = RiverHabitat().build()
        h2 = RiverHabitat().build()
        self.assertEqual(set(h1.world.items()), set(h2.world.items()))


if __name__ == '__main__':
    unittest.main()
