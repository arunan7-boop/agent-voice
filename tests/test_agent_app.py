import json
import tempfile
import unittest

from agent_app import AgentApp
from voice import Voice


class AgentAppTests(unittest.TestCase):
    def test_codex_speaks_with_the_same_voice_as_claude(self):
        # Arrange
        app = AgentApp.named("codex")
        # Act
        voice = app.voice
        # Assert
        self.assertEqual(voice, AgentApp.CLAUDE.voice)

    def test_codex_speaks_at_the_same_speed_as_claude(self):
        # Arrange
        app = AgentApp.named("codex")
        # Act
        speed = app.speed
        # Assert
        self.assertEqual(speed, AgentApp.CLAUDE.speed)

    def test_claude_keeps_1_point_1_times_normal_speed(self):
        # Arrange
        app = AgentApp.named("claude")
        # Act
        speed = app.speed
        # Assert
        self.assertEqual(speed, 1.1)

    def test_claude_speaks_with_an_american_female_voice(self):
        # Arrange
        app = AgentApp.named("claude")
        # Act
        voice = app.voice
        # Assert
        self.assertEqual(voice, Voice("af_heart"))

    def test_cursor_sends_its_reply_as_text(self):
        # Arrange
        hook_input = {"hook_event_name": "afterAgentResponse", "text": "The build passes."}
        # Act
        reply = AgentApp.named("cursor").reply_in(hook_input)
        # Assert
        self.assertEqual(reply, "The build passes.")

    def test_codex_sends_its_reply_as_the_last_assistant_message(self):
        # Arrange
        hook_input = {"hook_event_name": "Stop", "last_assistant_message": "Tests pass."}
        # Act
        reply = AgentApp.named("codex").reply_in(hook_input)
        # Assert
        self.assertEqual(reply, "Tests pass.")

    def test_antigravity_reply_is_the_last_model_turn_in_its_transcript(self):
        # Arrange
        lines = [
            {"role": "user", "parts": [{"text": "Run the tests."}]},
            {"role": "model", "parts": [{"text": "All green."}]},
        ]
        with tempfile.NamedTemporaryFile("w", suffix=".jsonl", delete=False) as transcript:
            transcript.write("\n".join(json.dumps(line) for line in lines))
        hook_input = {"hookEventName": "Stop", "transcriptPath": transcript.name}
        # Act
        reply = AgentApp.named("antigravity").reply_in(hook_input)
        # Assert
        self.assertEqual(reply, "All green.")

    def test_antigravity_reply_can_be_an_assistant_turn_with_plain_content(self):
        # Arrange
        lines = [
            {"role": "user", "content": "Run the tests."},
            {"role": "assistant", "content": "Two tests fail."},
        ]
        with tempfile.NamedTemporaryFile("w", suffix=".jsonl", delete=False) as transcript:
            transcript.write("\n".join(json.dumps(line) for line in lines))
        hook_input = {"hookEventName": "Stop", "transcriptPath": transcript.name}
        # Act
        reply = AgentApp.named("antigravity").reply_in(hook_input)
        # Assert
        self.assertEqual(reply, "Two tests fail.")

    def test_antigravity_is_told_to_stop_so_speaking_never_restarts_the_agent(self):
        # Arrange
        app = AgentApp.named("antigravity")
        # Act
        answer = app.hook_answer
        # Assert
        self.assertEqual(json.loads(answer), {"decision": "stop"})

    def test_claude_is_given_no_answer(self):
        # Arrange
        app = AgentApp.named("claude")
        # Act
        answer = app.hook_answer
        # Assert
        self.assertEqual(answer, "")

    def test_claude_and_codex_show_a_notice_to_the_person(self):
        for app in (AgentApp.CLAUDE, AgentApp.CODEX):
            with self.subTest(app=app):
                # Act
                answer = app.answer_with("Setting up.")
                # Assert
                self.assertEqual(json.loads(answer), {"systemMessage": "Setting up."})

    def test_an_app_that_cannot_show_a_notice_keeps_its_usual_answer(self):
        for app in (AgentApp.ANTIGRAVITY, AgentApp.CURSOR):
            with self.subTest(app=app):
                # Act
                answer = app.answer_with("Setting up.")
                # Assert
                self.assertEqual(answer, app.hook_answer)

    def test_with_nothing_to_tell_claude_is_given_no_answer(self):
        # Act
        answer = AgentApp.CLAUDE.answer_with("")
        # Assert
        self.assertEqual(answer, "")


if __name__ == "__main__":
    unittest.main()
