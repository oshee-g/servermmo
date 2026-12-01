"""Static packaging regression checks; not an in-game command parser.
Run after generating islands_datapack and rebuilding islands_datapack.zip:
    python3 -m unittest discover -s tools -p 'test_*.py'
"""
import json
from pathlib import Path
import re
import unittest
import zipfile

ROOT = Path(__file__).resolve().parents[1]
PACK = ROOT / 'islands_datapack'


class PackTests(unittest.TestCase):
    def test_modern_metadata(self):
        pack = json.loads((PACK / 'pack.mcmeta').read_text())['pack']
        self.assertEqual(pack['pack_format'], 121)
        self.assertEqual(pack['min_format'], [121, 0])
        self.assertEqual(pack['max_format'], [121, 0])

    def test_function_paths_and_references(self):
        functions = list((PACK / 'data/mmo/function').rglob('*.mcfunction'))
        self.assertEqual(len(functions), 312)
        for path in functions:
            for ns, name in re.findall(r'\bfunction ([a-z0-9_]+):([a-z0-9_/]+)', path.read_text()):
                self.assertTrue((PACK / f'data/{ns}/function/{name}.mcfunction').is_file(), (path, ns, name))
        for tag in ('load', 'tick'):
            values = json.loads((PACK / f'data/minecraft/tags/function/{tag}.json').read_text())['values']
            self.assertEqual(values, [f'mmo:{tag}'])
            self.assertTrue((PACK / f'data/mmo/function/{tag}.mcfunction').is_file())

    def test_zip_matches_pack(self):
        expected = {str(p.relative_to(PACK)): p.read_bytes() for p in PACK.rglob('*')
                    if p.is_file() and p.name != 'validation_report.txt'}
        with zipfile.ZipFile(ROOT / 'islands_datapack.zip') as archive:
            self.assertIsNone(archive.testzip())
            self.assertEqual(len(archive.namelist()), len(expected))
            self.assertEqual(set(archive.namelist()), set(expected))
            for name, data in expected.items():
                self.assertNotIn('/functions/', name)
                self.assertEqual(archive.read(name), data, name)


if __name__ == '__main__':
    unittest.main()
