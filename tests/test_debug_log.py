import tempfile
import unittest
from pathlib import Path

from debug_log import DebugLog


class DebugLogTests(unittest.TestCase):
    def test_nothing_is_written_until_debugging_is_switched_on(self):
        # Arrange
        folder = Path(tempfile.mkdtemp())
        log = DebugLog(switch=folder / "debug", file=folder / "hook.log")
        # Act
        log.write("speaking 12 characters")
        # Assert
        self.assertFalse((folder / "hook.log").exists())

    def test_a_line_is_written_while_debugging_is_switched_on(self):
        # Arrange
        folder = Path(tempfile.mkdtemp())
        (folder / "debug").touch()
        log = DebugLog(switch=folder / "debug", file=folder / "logs" / "hook.log")
        # Act
        log.write("speaking 12 characters")
        # Assert
        self.assertIn("speaking 12 characters", (folder / "logs" / "hook.log").read_text())


if __name__ == "__main__":
    unittest.main()
