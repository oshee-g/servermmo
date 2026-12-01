"""Night-light estimate and geometry regressions, not an in-game lighting test."""
import unittest

from generate_harbor import Harbor, support_problem, full_bottom
from harbor_lighting import audit


class LightingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.h=Harbor().build()
        cls.lighting=audit(cls.h)

    def test_interior_floors_have_estimated_night_light(self):
        self.assertGreaterEqual(self.lighting['checked_floor_cells'],900)
        self.assertEqual(self.lighting['unlit_cells'],[])
        self.assertGreaterEqual(self.lighting['minimum_estimated_light'],1)

    def test_previously_missing_lights_are_detected(self):
        broken=Harbor(); broken.world=dict(self.h.world)
        # New room lights cooperate: remove the whole warehouse group and the
        # tower's lower-room/stair lights, not just the original single sources.
        from harbor_warehouse import PENDANTS
        for p in ((26,153,-8),(26,153,-1),(-15,169,-36),
                  (-15,162,-37),(-15,157,-28),(-12,157,-28))+PENDANTS:
            broken.world[p]='air'
        result=audit(broken)
        rooms={item['room'] for item in result['unlit_cells']}
        self.assertTrue({'smith','store','watchtower'}.issubset(rooms))

    def test_hanging_lanterns_need_support_above(self):
        lamps=[p for p,b in self.h.world.items() if b=='lantern[hanging=true]']
        self.assertGreaterEqual(len(lamps),7)
        for p in lamps:
            self.assertIsNone(support_problem(self.h.world,p,'lantern[hanging=true]'))
            x,y,z=p; broken=dict(self.h.world); broken[x,y+1,z]='air'
            self.assertIsNotNone(support_problem(broken,p,'lantern[hanging=true]'))
        self.assertTrue(full_bottom('spruce_slab'))
        self.assertFalse(full_bottom('spruce_slab[type=top]'))

    def test_stairwell_rail_does_not_replace_two_wide_treads(self):
        for z in range(-15,-7):
            self.assertEqual(self.h.world[-18,156,z],'spruce_planks')
            self.assertEqual(self.h.world[-18,157,z],'spruce_fence')
        for i in range(6):
            for x in (-20,-19):
                self.assertEqual(self.h.world[x,151+i,-8-i],'spruce_stairs[facing=north]')


if __name__=='__main__': unittest.main()
