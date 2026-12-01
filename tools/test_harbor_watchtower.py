"""Watchtower regressions: both stair lanes, ladder landing and room access."""
import unittest
from generate_harbor import Harbor, reachable_feet, support_problem
from harbor_lighting import interior_cells
from harbor_watchtower import (GRADES, STEPS, LOWER, UPPER, GUARDS, windows,
                               routes, build, audit)


class WatchtowerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls): cls.h=Harbor().build()

    def broken(self):
        h=Harbor(); h.world=dict(self.h.world)
        h.heights=dict(self.h.heights)
        return h

    def test_watchtower_contracts(self):
        result=audit(self.h)
        self.assertEqual(result['issues'],[])
        self.assertEqual(result['checked_route_cells'],67)
        self.assertEqual(result['checked_approach_rail_cells'],14)
        self.assertEqual(result['checked_ladder_cells'],11)
        self.assertEqual(result['checked_landing_guard_cells'],2)
        self.assertEqual(result['checked_window_cells'],47)
        self.assertGreaterEqual(result['minimum_estimated_route_light'],1)

    def test_paired_treads_have_three_actual_rises_not_seven_stairs(self):
        levels=[GRADES[z] for z in sorted(GRADES,reverse=True)]
        self.assertEqual(levels[-1]-levels[0],3)
        self.assertEqual(STEPS,{-27,-29,-31})
        for z,y in GRADES.items():
            for x in (-14,-13):
                b='stone_brick_stairs[facing=north]' if z in STEPS else 'stone_bricks'
                self.assertEqual(self.h.world[x,y,z],b)
        h=self.broken(); h.world[-14,153,-26]='stone_brick_stairs[facing=north]'
        self.assertTrue(any('wrong stair or tread' in s for s in audit(h)['issues']))

    def test_both_stair_lanes_and_rising_headroom_are_required(self):
        for p in ((-14,155,-27),(-13,155,-27),(-14,159,-33)):
            with self.subTest(p=p):
                h=self.broken(); h.world[p]='spruce_log'
                self.assertTrue(any('blocked route' in s or 'low approach headroom' in s for s in audit(h)['issues']))
        h=self.broken(); h.world[-13,156,-32]='air'
        self.assertTrue(any('wrong stair or tread' in s for s in audit(h)['issues']))

    def test_stair_guards_and_supported_light_piers(self):
        for p in ((-15,155,-27),(-12,157,-31),(-15,156,-28)):
            h=self.broken(); h.world[p]='air'
            self.assertTrue(any('missing approach rail' in s or 'broken stair light pier' in s for s in audit(h)['issues']))
        h=self.broken(); h.world[-12,155,-29]='air'
        self.assertTrue(any('missing rail foundation' in s for s in audit(h)['issues']))

    def test_upper_ladder_exit_is_open_but_side_guards_are_required(self):
        for p in GUARDS:
            h=self.broken(); h.world[p]='air'
            self.assertTrue(any('missing ladder landing guard' in s for s in audit(h)['issues']))
        h=self.broken(); h.world[-15,167,-35]='dark_oak_fence'
        self.assertTrue(any('blocked route' in s for s in audit(h)['issues']))
        self.assertNotIn((-15,167,-35),GUARDS)
        self.assertIn((-15,167,-35),routes())

    def test_ladder_backing_and_reachable_base_are_preserved(self):
        for y in range(158,169):
            p=(-15,y,-34)
            self.assertIsNone(support_problem(self.h.world,p,self.h.world[p]))
        h=self.broken(); h.world[-15,165,-33]='glass_pane'
        self.assertTrue(any('missing ladder backing' in s for s in audit(h)['issues']))
        h=self.broken(); h.world[-15,162,-34]='air'
        self.assertTrue(any('broken ladder' in s for s in audit(h)['issues']))
        h=self.broken(); h.world[-14,157,-34]='stone_bricks'
        self.assertTrue(any('missing inner threshold step' in s for s in audit(h)['issues']))

    def test_windows_face_all_four_directions_without_removing_ladder_backing(self):
        for p in windows(): self.assertEqual(self.h.world[p],'glass_pane')
        self.assertNotIn((-15,168,-33),windows())
        h=self.broken(); h.world[-15,168,-39]='spruce_planks'
        self.assertTrue(any('broken observation window' in s for s in audit(h)['issues']))
        h=self.broken(); h.world[-12,160,-36]='air'
        self.assertTrue(any('broken observation window' in s for s in audit(h)['issues']))

    def test_fixtures_and_both_room_floors_are_audited(self):
        reachable=reachable_feet(self.h)
        for p in routes(): self.assertIn(p,reachable)
        rooms=set(interior_cells(self.h).values())
        self.assertTrue({'watchtower','watchtower_lower'}.issubset(rooms))
        for fixtures in (LOWER,UPPER):
            p=next(iter(fixtures)); h=self.broken(); h.world[p]='air'
            self.assertTrue(any('changed room fixture' in s for s in audit(h)['issues']))
            h=self.broken(); h.world[p[0],p[1]-1,p[2]]='air'
            self.assertTrue(any('unsupported room fixture' in s for s in audit(h)['issues']))

    def test_missing_lights_and_beams_are_detected(self):
        h=self.broken()
        for p,b in list(h.world.items()):
            if b.startswith(('lantern','campfire')): h.world[p]='air'
        result=audit(h)
        self.assertEqual(result['minimum_estimated_route_light'],0)
        self.assertTrue(any('unlit route in estimate' in s for s in result['issues']))
        h=self.broken(); h.world[-15,165,-37]='air'
        self.assertTrue(any('broken ceiling tie' in s for s in audit(h)['issues']))
        h=self.broken(); h.world[-15,164,-37]='air'
        self.assertTrue(any('broken pendant chain' in s for s in audit(h)['issues']))

    def test_tower_pass_is_idempotent(self):
        h=self.broken(); build(h)
        self.assertEqual(h.world,self.h.world)


if __name__=='__main__': unittest.main()
