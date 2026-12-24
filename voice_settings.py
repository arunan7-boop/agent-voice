"""The voices a person has chosen for their agent apps, kept in a small JSON file."""

import json
from dataclasses import dataclass
from pathlib import Path

from agent_app import AgentApp
from debug_log import DebugLog
from voice import SpeakingStyle, Voice


@dataclass(frozen=True)
class VoiceSettings:
    file: Path
    log: DebugLog

    def style_for(self, app: AgentApp) -> SpeakingStyle:
        if not self.file.exists():
            return app.style
        try:
            chosen = json.loads(self.file.read_text()).get(app.value, {})
            return SpeakingStyle(Voice(chosen.get("voice", app.voice.name)),
                                 chosen.get("speed", app.speed))
        except (OSError, ValueError, TypeError, AttributeError) as error:
            self.log.write(f"{app.value} keeps its own voice, {self.file.name} was refused: {error}")
            return app.style
