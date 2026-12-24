import tempfile
import unittest
from pathlib import Path

from speaker_status import SpeakerStatus


class SpeakerStatusTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.status = SpeakerStatus(Path(folder.name) / "agent-voice")

    def test_before_the_first_spoken_reply_the_person_is_told_about_the_download(self):
        # Act
        notice = self.status.notice
        # Assert
        self.assertIn("900 MB", notice)

    def test_once_a_reply_has_been_spoken_there_is_nothing_to_tell(self):
        # Arrange
        self.status.mark_spoken()
        # Act
        notice = self.status.notice
        # Assert
        self.assertEqual(notice, "")

    def test_a_failure_is_explained_with_its_reason(self):
        # Arrange
        self.status.mark_failed("No internet connection")
        # Act
        notice = self.status.notice
        # Assert
        self.assertIn("No internet connection", notice)

    def test_speaking_again_clears_an_earlier_failure(self):
        # Arrange
        self.status.mark_failed("No internet connection")
        self.status.mark_spoken()
        # Act
        notice = self.status.notice
        # Assert
        self.assertEqual(notice, "")

    def test_after_a_failure_the_speaker_may_go_online_again_to_repair_its_download(self):
        # Arrange
        self.status.mark_spoken()
        self.status.mark_failed("The model is missing")
        # Act
        has_spoken = self.status.has_spoken
        # Assert
        self.assertFalse(has_spoken)


if __name__ == "__main__":
    unittest.main()
