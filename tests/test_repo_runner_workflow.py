from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]
WORKFLOW = ROOT / ".github" / "workflows" / "build-plugins.yml"


class RepositoryRunnerWorkflowTests(unittest.TestCase):
    def test_repository_server_modes_run_on_self_hosted_runner(self):
        workflow = WORKFLOW.read_text(encoding="utf-8")
        for mode in (
            "start-repository-server",
            "restart-repository-server",
            "stop-repository-server",
        ):
            with self.subTest(mode=mode):
                self.assertIn(f"- {mode}", workflow)
                self.assertIn(f"inputs.mode == '{mode}'", workflow)

        self.assertIn("runs-on: [self-hosted, Windows, X64, servermmo]", workflow)
        self.assertIn("manage-repository-server.ps1", workflow)
        self.assertIn("clean: false", workflow)
        job = workflow.split("  repository-server:\n", 1)[1].split("\n  rcon-test-reward:", 1)[0]
        self.assertLess(job.index("Stop Paper before updating locked repository files"), job.index("Checkout repository without cleaning persistent server files"))

    def test_force_stop_is_explicit_and_targets_paper_on_the_server_port(self):
        workflow = WORKFLOW.read_text(encoding="utf-8")
        self.assertIn("- force-stop-server", workflow)
        job = workflow.split("  force-stop-server:\n", 1)[1].split("\n  repository-server:", 1)[0]
        self.assertIn("Get-NetTCPConnection -State Listen -LocalPort 25565", job)
        self.assertIn("paper(?:-", job)
        self.assertIn("Stop-Process -Id $processId -Force", job)

    def test_repository_server_is_independent_of_external_deploy_variable(self):
        workflow = WORKFLOW.read_text(encoding="utf-8")
        job = workflow.split("  repository-server:\n", 1)[1].split("\n  rcon-test-reward:", 1)[0]
        self.assertNotIn("EXTERNAL_SERVER_ROOT", job)
        manager = (ROOT / "server/scripts/manage-repository-server.ps1").read_text(encoding="utf-8")
        self.assertIn("Register-VisibleConsoleTask", manager)
        self.assertIn("LogonType Interactive", manager)
        self.assertIn("start.bat", manager)


if __name__ == "__main__":
    unittest.main()
