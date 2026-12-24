import json
import tempfile
import unittest

from reply import last_reply


class LastReplyTests(unittest.TestCase):
    def test_the_last_text_in_the_transcript_is_the_reply(self):
        # Arrange
        lines = [
            {"type": "user", "message": {"content": "Hello"}},
            {"type": "assistant", "message": {"content": [{"type": "text", "text": "Checking."}]}},
            {"type": "assistant", "message": {"content": [{"type": "tool_use", "name": "Bash"}]}},
            {"type": "assistant", "message": {"content": [{"type": "text", "text": "It works."}]}},
        ]
        with tempfile.NamedTemporaryFile("w", suffix=".jsonl", delete=False) as transcript:
            transcript.write("\n".join(json.dumps(line) for line in lines))
        # Act
        reply = last_reply({"transcript_path": transcript.name})
        # Assert
        self.assertEqual(reply, "It works.")

    def test_the_reply_in_the_hook_input_wins_over_the_transcript(self):
        # Arrange
        line = {"type": "assistant", "message": {"content": [{"type": "text", "text": "The reply before."}]}}
        with tempfile.NamedTemporaryFile("w", suffix=".jsonl", delete=False) as transcript:
            transcript.write(json.dumps(line))
        hook_input = {"transcript_path": transcript.name, "last_assistant_message": "This reply."}
        # Act
        reply = last_reply(hook_input)
        # Assert
        self.assertEqual(reply, "This reply.")


if __name__ == "__main__":
    unittest.main()
