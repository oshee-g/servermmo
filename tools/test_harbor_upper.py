"""Upper-precinct access, geometry, roof-joint and lighting regressions."""
import unittest
from generate_harbor import Harbor
from harbor_upper import audit, GRADES, STEPS


class UpperPrecinctTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls): cls.h=Harbor().build()

    def broken(self):
        h=Harbor(); h.world=dict(self.h.world)
        return h

    def test_upper_precinct_contracts(self):
        report=audit(self.h)
        self.assertEqual(report['issues'],[])
        self.assertEqual(report['checked_route_cells'],154)
        self.assertEqual(report['checked_stair_courses'],6)
        self.assertGreaterEqual(report['minimum_estimated_route_light'],1)

    def test_grades_are_monotonic_and_have_six_rises(self):
        levels=[GRADES[z] for z in sorted(GRADES,reverse=True)]
        self.assertEqual(levels[-1]-levels[0],6)
        self.assertTrue(all(b-a in (0,1) for a,b in zip(levels,levels[1:])))
        self.assertEqual(STEPS,{-7,-9,-11,-17,-19,-21})

    def test_old_lowered_threshold_approach_is_detected(self):
        h=self.broken(); h.world[3,156,-26]='air'; h.world[3,155,-26]='stone_brick_stairs[facing=north]'
        self.assertTrue(any('broken approach paving (3, 156, -26)' in s for s in audit(h)['issues']))

    def test_old_mini_awning_posts_cannot_block_new_approach(self):
        h=self.broken(); h.world[1,158,-25]='spruce_fence'
        self.assertTrue(any('blocked route (1, 157, -25)' in s for s in audit(h)['issues']))

    def test_half_slab_roof_joint_needs_solid_core(self):
        h=self.broken(); h.world[3,162,-24]='dark_oak_slab'; h.world[-3,162,-25]='dark_oak_slab[type=top]'
        issues=audit(h)['issues']
        self.assertTrue(any('missing roof core' in s for s in issues))
        self.assertTrue(any('floating roof slab' in s for s in issues))

    def test_tower_link_and_arch_must_remain_intact(self):
        h=self.broken(); h.world.pop((-14,158,-24)); h.world.pop((-16,154,-20))
        issues=audit(h)['issues']
        self.assertTrue(any('broken lintel' in s for s in issues))
        self.assertTrue(any('missing rail or pier' in s for s in issues))

    def test_cross_court_cannot_be_fenced_off(self):
        h=self.broken(); h.world[-8,154,-14]='stone_brick_wall'
        self.assertTrue(any('blocked route (-8, 154, -14)' in s for s in audit(h)['issues']))

    def test_stair_and_cross_court_guards_are_required(self):
        h=self.broken(); h.world.pop((7,155,-18)); h.world.pop((-5,154,-13))
        issues=audit(h)['issues']
        self.assertTrue(any('missing stair rail' in s for s in issues))
        self.assertTrue(any('missing cross-court guard' in s for s in issues))

    def test_night_estimate_detects_missing_lights(self):
        h=self.broken()
        for p,b in list(h.world.items()):
            if b.startswith(('lantern','campfire')): h.world[p]='air'
        result=audit(h)
        self.assertEqual(result['minimum_estimated_route_light'],0)
        self.assertTrue(any('unlit route in estimate' in s for s in result['issues']))


if __name__=='__main__': unittest.main()
