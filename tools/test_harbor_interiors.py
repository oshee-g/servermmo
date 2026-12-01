"""Regression checks for the tavern hearth and the relocated upstairs cabinet."""
import unittest
from generate_harbor import Harbor, support_problem
from harbor_interiors import audit, LOFT_BARRELS, LOFT_SERVICE_POINTS


class InteriorTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.h=Harbor().build()

    def broken(self):
        h=Harbor(); h.world=dict(self.h.world)
        return h

    def test_hearth_and_loft_contracts(self):
        result=audit(self.h)
        self.assertEqual(result['issues'],[])
        self.assertEqual(result['checked_masonry_cells'],120)
        self.assertEqual(result['checked_flue_cells'],37)

    def test_old_partition_and_barrel_collision_is_detected(self):
        h=self.broken()
        h.world[-31,157,-12]='barrel'
        h.world[-33,158,-12]='spruce_planks'
        issues=audit(h)['issues']
        self.assertEqual(sum('broken masonry' in s for s in issues),2)

    def test_roof_or_furniture_cannot_block_smoke_channel(self):
        for y,block in ((158,'lantern'),(163,'dark_oak_planks'),(168,'brick_slab')):
            with self.subTest(y=y):
                h=self.broken(); h.world[-32,y,-13]=block
                self.assertTrue(any('blocked flue' in s for s in audit(h)['issues']))

    def test_signal_fire_is_supported_and_guarded(self):
        p=(-32,151,-13)
        self.assertIsNone(support_problem(self.h.world,p,self.h.world[p]))
        h=self.broken(); h.world[-31,151,-13]='air'; h.world[-32,150,-13]='spruce_planks'
        issues=audit(h)['issues']
        self.assertIn('tavern hearth missing grate',issues)
        self.assertIn('tavern signal fire missing hay substrate',issues)

    def test_storage_and_standing_positions_are_separate(self):
        for barrel,stand in zip(LOFT_BARRELS,LOFT_SERVICE_POINTS):
            self.assertEqual(sum(abs(a-b) for a,b in zip(barrel,stand)),1)
        h=self.broken(); h.world[LOFT_SERVICE_POINTS[0]]='barrel'
        self.assertTrue(any('blocked service point' in s for s in audit(h)['issues']))


if __name__=='__main__': unittest.main()
