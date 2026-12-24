import json
import subprocess
import tempfile
import unittest
from pathlib import Path

LAUNCHER = Path(__file__).resolve().parent.parent / "hooks" / "agent-voice"


class LauncherWithoutUvTests(unittest.TestCase):
    """Runs a copy of the launcher that looks for uv only in an empty home folder."""

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.home = Path(folder.name)
        self.launcher = self.home / "agent-voice"
        self.launcher.write_text(LAUNCHER.read_text().replace("/opt/homebrew/bin", "/none")
                                 .replace("/usr/local/bin", "/none"))

    def answer_to(self, app):
        return subprocess.run(["/bin/sh", str(self.launcher), app], input="{}", text=True, capture_output=True,
                              env={"HOME": str(self.home), "PATH": "/usr/bin:/bin"})

    def test_claude_tells_the_person_how_to_install_uv(self):
        # Act
        finished = self.answer_to("claude")
        # Assert
        self.assertIn("brew install uv", json.loads(finished.stdout or "{}").get("systemMessage", ""))

    def test_an_app_that_cannot_show_a_message_gets_its_usual_answer(self):
        for app, answer in (("antigravity", '{"decision": "stop"}'), ("cursor", "")):
            with self.subTest(app=app):
                # Act
                finished = self.answer_to(app)
                # Assert
                self.assertEqual(finished.stdout.strip(), answer)

    def test_a_muted_person_is_not_told_about_uv(self):
        # Arrange
        settings = self.home / ".config" / "agent-voice"
        settings.mkdir(parents=True)
        (settings / "off").touch()
        # Act
        finished = self.answer_to("claude")
        # Assert
        self.assertEqual(finished.stdout, "")


if __name__ == "__main__":
    unittest.main()
