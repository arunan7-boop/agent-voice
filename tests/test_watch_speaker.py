import sys
import tempfile
import unittest
from pathlib import Path

from speaker_status import SpeakerStatus
from watch_speaker import watch


class WatchSpeakerTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.status = SpeakerStatus(Path(folder.name))

    def test_a_speaker_that_fails_leaves_its_last_error_line_as_the_reason(self):
        # Arrange
        speaker = [sys.executable, "-c", "import sys; sys.exit('Resolving packages\\nNo internet connection\\n')"]
        # Act
        watch(speaker, self.status)
        # Assert
        self.assertIn("reply: No internet connection", self.status.notice)

    def test_a_speaker_that_works_records_no_failure(self):
        # Arrange
        self.status.mark_spoken()
        # Act
        watch([sys.executable, "-c", "import sys; print('a harmless warning', file=sys.stderr)"], self.status)
        # Assert
        self.assertEqual(self.status.notice, "")

    def test_a_speaker_that_fails_without_a_word_is_still_reported(self):
        # Act
        watch([sys.executable, "-c", "import sys; sys.exit(3)"], self.status)
        # Assert
        self.assertIn("the speaker stopped with code 3", self.status.notice)

    def test_the_reason_is_the_error_itself_and_not_the_indented_details_under_it(self):
        # Arrange
        speaker = [sys.executable, "-c", "import sys; sys.exit('error: Failed to fetch torch\\n  cause: refused')"]
        # Act
        watch(speaker, self.status)
        # Assert
        self.assertIn("reply: error: Failed to fetch torch", self.status.notice)


if __name__ == "__main__":
    unittest.main()
