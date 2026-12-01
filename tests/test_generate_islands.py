import gzip
import hashlib
import json
import re
import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile

from tools import generate_islands as islands


def parse_nbt_root(data):
    offset = 0

    def take(size):
        nonlocal offset
        result = data[offset:offset + size]
        if len(result) != size:
            raise ValueError("truncated NBT")
        offset += size
        return result

    def read_string():
        length = int.from_bytes(take(2), "big")
        return take(length).decode("utf-8")

    def read_value(tag_type):
        if tag_type == 1:
            return int.from_bytes(take(1), "big", signed=True)
        if tag_type == 3:
            return int.from_bytes(take(4), "big", signed=True)
        if tag_type == 8:
            return read_string()
        if tag_type == 9:
            element_type = take(1)[0]
            count = int.from_bytes(take(4), "big", signed=True)
            if count < 0 or (count and element_type == 0):
                raise ValueError("invalid NBT list header")
            return [read_value(element_type) for _ in range(count)]
        if tag_type == 10:
            result = {}
            while True:
                child_type = take(1)[0]
                if child_type == 0:
                    return result
                child_name = read_string()
                result[child_name] = read_value(child_type)
        if tag_type == 11:
            count = int.from_bytes(take(4), "big", signed=True)
            return [int.from_bytes(take(4), "big", signed=True) for _ in range(count)]
        raise ValueError(f"unsupported NBT tag type {tag_type}")

    root_type = take(1)[0]
    if root_type != 10 or read_string() != "":
        raise ValueError("structure NBT root must be an unnamed compound")
    return read_value(root_type)


class IslandGeneratorTests(unittest.TestCase):
    def test_legacy_structure_generator_catalog_remains_available(self):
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
                    parsed = parse_nbt_root(raw)
                    self.assertEqual(parsed["size"], [islands.WIDTH, islands.HEIGHT, islands.WIDTH])
                    self.assertTrue(parsed["blocks"])
                    self.assertEqual(len(parsed["blocks"][0]["pos"]), 3)
                    self.assertGreater(len(raw), len(blocks) * 8)
                    fingerprint = hashlib.sha256(compressed).hexdigest()
                    self.assertNotIn(fingerprint, fingerprints)
                    fingerprints.add(fingerprint)

    def test_modern_and_legacy_format_parser(self):
        self.assertEqual(islands.parse_pack_format("121.0"), (121, 0))
        self.assertEqual(islands.parse_pack_format("81"), (81, 0))

    def test_pack_contains_all_100_islands_and_valid_function_references(self):
        root = islands.ROOT
        modules = sorted((root / "island_gen" / "isles").glob("i[0-9][0-9][0-9].py"))
        self.assertEqual([p.stem for p in modules], [f"i{i:03d}" for i in range(1, 101)])

        with ZipFile(root / "servermmo-islands-datapack.zip") as archive:
            names = set(archive.namelist())
            functions = {name for name in names
                         if name.startswith("data/islands/function/") and name.endswith(".mcfunction")}
            locations = {"islands:" + name[len("data/islands/function/"):-len(".mcfunction")]
                         for name in functions}
            island_entries = {name for name in functions
                              if re.fullmatch(r"data/islands/function/i/\d{3}/go\.mcfunction", name)}
            self.assertEqual(len(island_entries), 100)
            self.assertIn("data/islands/function/tp/100.mcfunction", functions)
            self.assertIn("pack.mcmeta", names)
            meta = json.loads(archive.read("pack.mcmeta"))
            self.assertEqual(meta["pack"]["description"], "100 летающих островов v4")
            self.assertEqual(meta["pack"]["min_format"], [121, 0])
            self.assertEqual(meta["pack"]["max_format"], [121, 0])
            self.assertNotIn("pack_format", meta["pack"])
            start = archive.read("data/islands/function/start.mcfunction").decode("utf-8")
            self.assertIn("Начинаю постройку 100 островов", start)
            self.assertIn("function islands:i/001/go", start)

            missing = set()
            for name in functions:
                text = archive.read(name).decode("utf-8")
                self.assertNotRegex(text, r'minecraft:"\+\(')
                for location in re.findall(r"\bfunction\s+(islands:[a-z0-9_./-]+)", text):
                    if location not in locations:
                        missing.add((name, location))
            self.assertEqual(missing, set())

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
