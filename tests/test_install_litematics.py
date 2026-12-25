import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class LitematicaImporterTests(unittest.TestCase):
    def test_double_click_launcher_runs_sta_powershell_script(self):
        launcher = (ROOT / "install-litematics.bat").read_text(encoding="utf-8")
        self.assertIn("powershell.exe", launcher)
        self.assertIn("-STA", launcher)
        self.assertIn("tools\\install_litematics.ps1", launcher)

    def test_downloader_targets_catalog_and_downloads_litematic_links(self):
        script = (ROOT / "tools" / "install_litematics.ps1").read_text(encoding="utf-8")
        self.assertIn("https://buildschematics.com/schematics/theme/island", script)
        self.assertIn("$Wanted = 100", script)
        self.assertIn("dl2.buildschematics.com", script)
        self.assertIn("-OutFile $temporary", script)
        self.assertIn("Join-Path $gameDir 'schematics'", script)
        self.assertIn("island_schematics_manifest.csv", script)
        self.assertIn("does not paste blocks into the world", script)
        self.assertNotIn("server\\world", script)

    def test_readme_explains_one_click_download_and_import_boundary(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        self.assertIn("install-litematics.bat", readme)
        self.assertIn("Скачать схемы Litematica в один клик", readme)
        self.assertIn("не размещает блоки автоматически", readme)


if __name__ == "__main__":
    unittest.main()
