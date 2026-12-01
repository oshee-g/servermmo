"""Workshop and market regressions against decoration/structure collisions."""
import unittest
from generate_harbor import Harbor
from harbor_workspaces import audit


class WorkspaceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls): cls.h=Harbor().build()

    def broken(self):
        h=Harbor(); h.world=dict(self.h.world)
        return h

    def test_market_and_smith_contracts(self):
        report=audit(self.h)
        self.assertEqual(report['issues'],[])
        self.assertEqual(report['checked_service_points'],27)
        self.assertEqual(report['checked_market_deck_cells'],70)
        self.assertEqual(report['checked_smith_roof_cells'],144)

    def test_old_planter_collision_is_detected(self):
        h=self.broken(); h.world[39,150,-8]='composter[level=8]'
        h.world[39,151,-8]='flowering_azalea_leaves[persistent=true]'
        self.assertTrue(any('smith bench overwritten' in s for s in audit(h)['issues']))

    def test_missing_roof_backing_and_posts_are_detected(self):
        h=self.broken(); h.world.pop((39,155,-5)); h.world.pop((42,153,3))
        issues=audit(h)['issues']
        self.assertTrue(any('missing roof backing' in s for s in issues))
        self.assertTrue(any('broken canopy post' in s for s in issues))

    def test_roof_half_slab_cannot_float_above_its_backing(self):
        h=self.broken(); h.world[39,156,-5]='spruce_slab[type=top]'
        self.assertTrue(any('missing roof skin' in s for s in audit(h)['issues']))

    def test_lowered_market_floor_is_detected(self):
        h=self.broken(); h.world[13,144,23]='air'
        self.assertTrue(any('market missing deck' in s for s in audit(h)['issues']))

    def test_market_beams_and_counter_are_required(self):
        h=self.broken(); h.world.pop((-12,148,23)); h.world.pop((13,145,24))
        issues=audit(h)['issues']
        self.assertTrue(any('broken ridge beam' in s for s in issues))
        self.assertTrue(any('missing counter' in s for s in issues))

    def test_decor_cannot_occupy_seller_headroom(self):
        h=self.broken(); h.world[13,146,25]='barrel'
        self.assertTrue(any('blocked service point (13, 145, 25)' in s for s in audit(h)['issues']))


if __name__=='__main__': unittest.main()
