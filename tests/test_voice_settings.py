import tempfile
import unittest
from pathlib import Path

from agent_app import AgentApp
from debug_log import DebugLog
from voice import Voice
from voice_settings import VoiceSettings


class VoiceSettingsTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.file = Path(folder.name) / "voices.json"
        self.log_file = Path(folder.name) / "hook.log"
        # The log's switch is the folder itself, which exists, so the log is on.
        self.settings = VoiceSettings(self.file, DebugLog(Path(folder.name), self.log_file))

    def test_an_app_speaks_with_the_voice_chosen_for_it(self):
        # Arrange
        self.file.write_text('{"codex": {"voice": "bm_george"}}')
        # Act
        style = self.settings.style_for(AgentApp.CODEX)
        # Assert
        self.assertEqual(style.voice, Voice("bm_george"))

    def test_an_app_speaks_at_the_speed_chosen_for_it(self):
        # Arrange
        self.file.write_text('{"claude": {"voice": "af_bella", "speed": 1.3}}')
        # Act
        style = self.settings.style_for(AgentApp.CLAUDE)
        # Assert
        self.assertEqual(style.speed, 1.3)

    def test_an_app_that_only_chooses_a_speed_keeps_its_own_voice(self):
        # Arrange
        self.file.write_text('{"claude": {"speed": 0.9}}')
        # Act
        style = self.settings.style_for(AgentApp.CLAUDE)
        # Assert
        self.assertEqual(style.voice, AgentApp.CLAUDE.voice)

    def test_an_app_missing_from_the_file_keeps_its_own_style(self):
        # Arrange
        self.file.write_text('{"codex": {"voice": "bm_george"}}')
        # Act
        style = self.settings.style_for(AgentApp.CLAUDE)
        # Assert
        self.assertEqual(style.voice, AgentApp.CLAUDE.voice)

    def test_with_no_settings_file_an_app_keeps_its_own_style(self):
        # Act
        style = self.settings.style_for(AgentApp.CODEX)
        # Assert
        self.assertEqual(style, AgentApp.CODEX.style)

    def test_a_broken_settings_file_never_silences_the_app(self):
        for content in ("{not json", "[]", '{"claude": "af_bella"}', '{"claude": {"voice": 7}}'):
            with self.subTest(content=content):
                # Arrange
                self.file.write_text(content)
                # Act
                style = self.settings.style_for(AgentApp.CLAUDE)
                # Assert
                self.assertEqual(style, AgentApp.CLAUDE.style)

    def test_the_debug_log_says_why_a_choice_was_refused(self):
        # Arrange
        self.file.write_text('{"claude": {"voice": "zf_xiaobei"}}')
        # Act
        self.settings.style_for(AgentApp.CLAUDE)
        # Assert
        self.assertIn("zf_xiaobei", self.log_file.read_text())


if __name__ == "__main__":
    unittest.main()
