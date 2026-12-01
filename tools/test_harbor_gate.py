"""Gate circulation, lodge, gallery and terminal barrier regressions."""
import unittest
from generate_harbor import Harbor, reachable_feet
from harbor_gate import audit, NORTH_GRADES


class GateTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls): cls.h=Harbor().build()

    def broken(self):
        h=Harbor(); h.world=dict(self.h.world)
        return h

    def test_gate_precinct_contracts(self):
        report=audit(self.h)
        self.assertEqual(report['issues'],[])
        self.assertEqual(report['checked_route_cells'],315)
        self.assertEqual(report['checked_terminal_barrier_cells'],20)
        self.assertGreaterEqual(report['minimum_estimated_route_light'],1)

    def test_future_exit_is_closed_at_every_height(self):
        self.assertNotIn((57,151,-14),reachable_feet(self.h))
        for y in (151,154):
            h=self.broken(); h.world.pop((57,y,-14))
            self.assertTrue(any('open terminal barrier' in s for s in audit(h)['issues']))

    def test_gallery_edges_require_rails(self):
        h=self.broken(); h.world.pop((47,151,-5)); h.world.pop((35,151,8))
        issues=audit(h)['issues']
        self.assertTrue(any('missing gallery east rail' in s for s in issues))
        self.assertTrue(any('missing gallery south rail' in s for s in issues))

    def test_support_heads_and_arch_lintel_are_required(self):
        h=self.broken(); h.world.pop((36,148,8)); h.world.pop((54,155,-14))
        issues=audit(h)['issues']
        self.assertTrue(any('broken support head' in s for s in issues))
        self.assertTrue(any('broken arch lintel' in s for s in issues))

    def test_lodge_roof_needs_skin_and_backing(self):
        h=self.broken(); h.world.pop((45,158,-23)); h.world.pop((45,157,-23))
        issues=audit(h)['issues']
        self.assertTrue(any('lodge broken roof' in s for s in issues))
        self.assertTrue(any('missing roof backing' in s for s in issues))

    def test_guard_room_and_door_need_headroom(self):
        h=self.broken(); h.world[46,152,-20]='spruce_planks'; h.world[45,151,-18]='barrel'
        issues=audit(h)['issues']
        self.assertTrue(any('blocked route (46, 151, -20)' in s for s in issues))
        self.assertTrue(any('blocked route (45, 151, -18)' in s for s in issues))

    def test_cargo_cannot_block_workshop_loop(self):
        h=self.broken(); h.world[45,151,0]='barrel'; h.world[34,151,-14]='barrel'
        issues=audit(h)['issues']
        self.assertTrue(any('blocked route (45, 151, 0)' in s for s in issues))
        self.assertTrue(any('blocked route (34, 151, -14)' in s for s in issues))

    def test_northern_return_has_three_graded_rises(self):
        levels=[NORTH_GRADES[x] for x in sorted(NORTH_GRADES)]
        self.assertEqual(levels[0]-levels[-1],3)
        self.assertTrue(all(a-b in (0,1) for a,b in zip(levels,levels[1:])))
        h=self.broken(); h.world[18,153,-14]='stone_brick_stairs[facing=east]'
        self.assertTrue(any('wrong northern stair' in s for s in audit(h)['issues']))

    def test_upper_cross_court_exit_stays_open(self):
        h=self.broken(); h.world[12,154,-14]='stone_brick_wall'
        self.assertTrue(any('blocked route (12, 154, -14)' in s for s in audit(h)['issues']))

    def test_night_estimate_detects_missing_lighting(self):
        h=self.broken()
        for p,b in list(h.world.items()):
            if b.startswith(('lantern','campfire')): h.world[p]='air'
        result=audit(h)
        self.assertEqual(result['minimum_estimated_route_light'],0)
        self.assertTrue(any('unlit route in estimate' in s for s in result['issues']))


if __name__=='__main__': unittest.main()
