import gzip
import hashlib
import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile

from tools import generate_islands as islands


class IslandGeneratorTests(unittest.TestCase):
    def test_source_names_are_exactly_90_unique(self):
        names = islands.read_mob_names()
        self.assertEqual(len(names), 90)
        self.assertEqual(len(set(names)), 90)

    def test_sampled_templates_are_unique_and_inside_bounds(self):
        names = islands.read_mob_names()
        fingerprints = set()
        palettes = set()
        habitats = set()
        for index in (1, 2, 3):
            spec = islands.build_island(index, names[index - 1], 20261004, (index - 1) % 10, (index - 1) // 10)
            self.assertNotIn(tuple(spec.palette), palettes)
            self.assertNotIn(spec.biome, habitats)
            palettes.add(tuple(spec.palette))
            habitats.add(spec.biome)
            self.assertGreater(len(spec.structure), 30_000)
            layers = (spec.structure, spec.decorations, spec.bridges)
            self.assertTrue(all(layers))
            with tempfile.TemporaryDirectory() as directory:
                for layer_index, blocks in enumerate(layers):
                    self.assertTrue(all(0 <= x < islands.WIDTH and 0 <= z < islands.WIDTH and 0 <= y < islands.HEIGHT
                                        for x, y, z in blocks))
                    self.assertFalse(any("[" in block or " " in block for block in blocks.values()))
                    path = Path(directory) / f"layer-{layer_index}.nbt"
                    islands.write_structure(path, blocks, islands.DATA_VERSION_DEFAULT)
                    compressed = path.read_bytes()
                    self.assertEqual(compressed[:2], b"\x1f\x8b")
                    raw = gzip.decompress(compressed)
                    self.assertEqual(raw[0], islands.TAG_COMPOUND)
                    self.assertGreater(len(raw), len(blocks) * 8)
                    fingerprint = hashlib.sha256(compressed).hexdigest()
                    self.assertNotIn(fingerprint, fingerprints)
                    fingerprints.add(fingerprint)

    def test_modern_and_legacy_format_parser(self):
        self.assertEqual(islands.parse_pack_format("121.0"), (121, 0))
        self.assertEqual(islands.parse_pack_format("81"), (81, 0))

    def test_build_scheduler_queues_the_next_island(self):
        source = (islands.ROOT / "tools" / "generate_islands.py").read_text(encoding="utf-8")
        self.assertIn('"schedule function servermmo:build/next 2t replace",', source)
        with ZipFile(islands.ROOT / "servermmo-islands-datapack.zip") as archive:
            function = archive.read("data/servermmo/function/build/place_current.mcfunction").decode("utf-8")
            tick = archive.read("data/servermmo/function/tick.mcfunction").decode("utf-8")
            queue = archive.read("data/servermmo/function/build/queue.mcfunction").decode("utf-8")
            teleport = archive.read("data/servermmo/function/teleport/island_01.mcfunction").decode("utf-8")
        self.assertIn("schedule function servermmo:build/next 2t replace", function)
        self.assertIn("sm_island_tp=1..90", tick)
        self.assertIn("servermmo.island_origin", queue)
        self.assertIn("run tp @s", teleport)

    def test_install_uses_repository_relative_paths(self):
        root = islands.ROOT
        launcher = (root / "install-islands.bat").read_text(encoding="utf-8")
        root_start = (root / "start-server.bat").read_text(encoding="utf-8")
        startup = (root / "server" / "start.bat").read_text(encoding="utf-8")
        installer = (root / "server" / "scripts" / "install-islands.ps1").read_text(encoding="utf-8")
        workflow = (root / ".github" / "workflows" / "build-plugins.yml").read_text(encoding="utf-8")
        self.assertIn("%~dp0", launcher)
        self.assertIn("%~dp0", root_start)
        self.assertIn("server\\start.bat", root_start)
        self.assertIn("%~dp0", startup)
        self.assertIn("servermmo-islands-datapack.zip", installer)
        self.assertIn("level-name", installer)
        self.assertIn("vars.EXTERNAL_SERVER_ROOT", workflow)
        self.assertNotIn("vars.SERVER_ROOT ||", workflow)
        old_machine_path = "C:" + "\\Users\\123\\Desktop\\server"
        self.assertNotIn(old_machine_path, workflow)
        self.assertNotIn(old_machine_path, (root / "README.md").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
