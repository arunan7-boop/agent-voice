"""The agent apps whose replies are spoken, and how each one is heard."""

import json
from enum import Enum

from reply import last_model_turn, last_reply
from voice import SpeakingStyle, Voice


class AgentApp(Enum):
    ANTIGRAVITY = "antigravity"
    CLAUDE = "claude"
    CODEX = "codex"
    CURSOR = "cursor"

    @classmethod
    def named(cls, name: str) -> "AgentApp":
        return cls(name)

    @property
    def voice(self) -> Voice:
        return Voice("af_heart")

    @property
    def speed(self) -> float:
        return 1.1

    @property
    def style(self) -> SpeakingStyle:
        return SpeakingStyle(self.voice, self.speed)

    @property
    def hook_answer(self) -> str:
        return '{"decision": "stop"}' if self is AgentApp.ANTIGRAVITY else ""

    def answer_with(self, notice: str) -> str:
        """The hook answer, carrying a notice for the person in the apps that can show one."""
        if notice and self in (AgentApp.CLAUDE, AgentApp.CODEX):
            return json.dumps({"systemMessage": notice})
        return self.hook_answer

    def reply_in(self, hook_input: dict) -> str:
        if self is AgentApp.ANTIGRAVITY:
            return last_model_turn(hook_input["transcriptPath"])
        if self is AgentApp.CURSOR:
            return hook_input["text"]
        return last_reply(hook_input)
