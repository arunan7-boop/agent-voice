import unittest

from speech import speech_text


class SpeechTextTests(unittest.TestCase):
    def test_bold_markers_are_not_spoken(self):
        # Arrange
        reply = "**Kokoro works** on its own."
        # Act
        spoken = speech_text(reply)
        # Assert
        self.assertEqual(spoken, "Kokoro works on its own.")

    def test_every_sentence_is_spoken(self):
        # Arrange
        reply = "It works. It takes three seconds. Here is the detail."
        # Act
        spoken = speech_text(reply)
        # Assert
        self.assertEqual(spoken, "It works. It takes three seconds. Here is the detail.")

    def test_a_decimal_percentage_is_said_in_words(self):
        # Arrange
        reply = "It took 2.8% longer."
        # Act
        spoken = speech_text(reply)
        # Assert
        self.assertEqual(spoken, "It took 2 point 8 percent longer.")

    def test_confidence_tags_are_not_spoken(self):
        # Arrange
        reply = "It works on its own. [Certain: measured]"
        # Act
        spoken = speech_text(reply)
        # Assert
        self.assertEqual(spoken, "It works on its own.")

    def test_inline_code_is_spoken_without_backticks(self):
        # Arrange
        reply = "Type `/add-dir` first."
        # Act
        spoken = speech_text(reply)
        # Assert
        self.assertEqual(spoken, "Type /add-dir first.")

    def test_code_blocks_are_not_spoken(self):
        # Arrange
        reply = "```bash\nls -la\n```\nThat lists the files."
        # Act
        spoken = speech_text(reply)
        # Assert
        self.assertEqual(spoken, "That lists the files.")

    def test_bullet_items_are_spoken_without_their_markers(self):
        # Arrange
        reply = "It works.\n\n- A detail.\n* Another.\n• A third.\n\nThat is all."
        # Act
        spoken = speech_text(reply)
        # Assert
        self.assertEqual(spoken, "It works. A detail. Another. A third. That is all.")

    def test_a_bullet_item_without_closing_punctuation_ends_with_a_full_stop(self):
        # Arrange
        reply = "Two facts:\n- Mac only\n- Free to use"
        # Act
        spoken = speech_text(reply)
        # Assert
        self.assertEqual(spoken, "Two facts: Mac only. Free to use.")

    def test_numbered_list_items_are_spoken_without_their_numbers(self):
        # Arrange
        reply = "Two steps.\n1. Read the log.\n2. Fix the hook\nDone."
        # Act
        spoken = speech_text(reply)
        # Assert
        self.assertEqual(spoken, "Two steps. Read the log. Fix the hook. Done.")

    def test_a_table_divider_row_is_not_spoken(self):
        # Arrange
        reply = "Before.\n|---|:---:|\nAfter."
        # Act
        spoken = speech_text(reply)
        # Assert
        self.assertEqual(spoken, "Before. After.")

    def test_a_table_row_is_spoken_as_its_cells_separated_by_commas(self):
        # Arrange
        reply = "| Risk | Level |\n|---|---|\n| Slow models | Critical |"
        # Act
        spoken = speech_text(reply)
        # Assert
        self.assertEqual(spoken, "Risk, Level. Slow models, Critical.")

    def test_a_heading_is_spoken_without_its_hash_marks(self):
        # Arrange
        reply = "## What the repo is\nA voice agent."
        # Act
        spoken = speech_text(reply)
        # Assert
        self.assertEqual(spoken, "What the repo is. A voice agent.")


if __name__ == "__main__":
    unittest.main()
