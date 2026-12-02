"""Regression tests for the full civic-spine redesign."""
import unittest
from generate_harbor import Harbor, base, support_problem
from harbor_public_spaces import audit, FLOORS, STAIR_COURSES


class PublicSpaceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls): cls.h=Harbor().build()

    def broken(self):
        h=Harbor(); h.world=dict(self.h.world)
        return h

    def test_routes_and_structures(self):
        report=audit(self.h)
        self.assertEqual(report['issues'],[])
        self.assertEqual(report['checked_stair_courses'],6)
        self.assertEqual(report['checked_route_cells'],196)

    def test_grade_has_no_two_block_jump(self):
        levels=[FLOORS[z] for z in sorted(FLOORS)]
        self.assertEqual(levels[0]-levels[-1],6)
        self.assertTrue(all(a-b in (0,1) for a,b in zip(levels,levels[1:])))
        self.assertEqual(set(STAIR_COURSES),{13,15,17,19,21,23})

    def test_wrong_step_orientation_and_obstruction_are_detected(self):
        h=self.broken(); h.world[0,148,17]='stone_brick_stairs[facing=south]'
        h.world[0,148,18]='barrel'
        issues=audit(h)['issues']
        self.assertTrue(any('broken paving (0, 148, 17)' in s for s in issues))
        self.assertTrue(any('blocked route (0, 148, 18)' in s for s in issues))

    def test_terrace_entries_cannot_be_fenced_off(self):
        h=self.broken(); h.world[7,148,18]='stone_brick_wall'
        self.assertTrue(any('blocked route (7, 148, 18)' in s for s in audit(h)['issues']))

    def test_retaining_walls_and_outer_rails_are_required(self):
        h=self.broken(); h.world.pop((-12,149,12)); h.world.pop((18,148,16)); h.world.pop((12,151,12))
        issues=audit(h)['issues']
        self.assertTrue(any('broken retaining wall' in s for s in issues))
        self.assertTrue(any('missing outer rail' in s for s in issues))
        self.assertTrue(any('missing upper guard' in s for s in issues))

    def test_pergola_slat_sits_on_beams_and_light_is_supported(self):
        for x in (-17,-15,-13,-11,-9):
            for z in (13,16):
                self.assertEqual(self.h.world[x,152,z],'spruce_log[axis=x]')
                self.assertEqual(base(self.h.world[x,153,z]),'spruce_slab')
        p=(-13,151,13)
        self.assertIsNone(support_problem(self.h.world,p,self.h.world[p]))
        h=self.broken(); h.world.pop((-13,152,13))
        self.assertTrue(any('pergola broken beam' in s for s in audit(h)['issues']))
        self.assertIsNotNone(support_problem(h.world,p,h.world[p]))

    def test_night_estimate_detects_lost_lighting(self):
        h=self.broken()
        for p,b in list(h.world.items()):
            if b.startswith(('lantern','campfire')): h.world[p]='air'
        result=audit(h)
        self.assertEqual(result['minimum_estimated_route_light'],0)
        self.assertTrue(any('unlit route in estimate' in s for s in result['issues']))

    def test_fixtures_must_remain_accessible(self):
        h=self.broken(); h.world[12,149,15]='barrel'
        self.assertTrue(any('blocked route (12, 148, 15)' in s for s in audit(h)['issues']))


if __name__=='__main__': unittest.main()
