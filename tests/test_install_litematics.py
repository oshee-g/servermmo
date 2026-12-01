import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class LitematicaImporterTests(unittest.TestCase):
    def test_double_click_launcher_runs_sta_powershell_script(self):
        launcher = (ROOT / "install-litematics.bat").read_text(encoding="utf-8")
        self.assertIn("powershell.exe", launcher)
        self.assertIn("-STA", launcher)
        self.assertIn("tools\\install_litematics.ps1", launcher)

    def test_importer_copies_litematics_to_client_folder_only(self):
        script = (ROOT / "tools" / "install_litematics.ps1").read_text(encoding="utf-8")
        self.assertIn("$destination = Join-Path $minecraftRoot 'schematics'", script)
        self.assertIn("$file.Extension -ieq '.litematic'", script)
        self.assertIn("$file.Extension -ieq '.zip'", script)
        self.assertIn("[System.IO.Path]::GetExtension($entry.Name) -ine '.litematic'", script)
        self.assertIn("-FileName $entry.Name", script)
        self.assertNotIn("server\\world", script)
        self.assertIn("does not place blocks in a world", script)

    def test_readme_explains_manual_download_and_import_boundary(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        self.assertIn("install-litematics.bat", readme)
        self.assertIn("не строит блоки сам", readme)


if __name__ == "__main__":
    unittest.main()
