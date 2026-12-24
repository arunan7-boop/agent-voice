"""Whether the speaker has worked on this Mac yet, and what to tell the person when it hasn't."""

from dataclasses import dataclass
from pathlib import Path

SETTING_UP = ("agent-voice is setting up. The first run downloads about 900 MB, so replies stay silent "
              "for a few minutes. You don't need to do anything.")


@dataclass(frozen=True)
class SpeakerStatus:
    folder: Path

    @property
    def has_spoken(self) -> bool:
        return self._spoken.exists()

    @property
    def notice(self) -> str:
        if self._problem.exists():
            return (f"agent-voice could not speak your last reply: {self._problem.read_text()}\n"
                    "Check your internet connection; it tries again on every reply. Help: https://github.com/arunan7-boop/agent-voice")
        return "" if self.has_spoken else SETTING_UP

    def mark_spoken(self) -> None:
        self.folder.mkdir(parents=True, exist_ok=True)
        self._spoken.touch()
        self._problem.unlink(missing_ok=True)

    def mark_failed(self, reason: str) -> None:
        self.folder.mkdir(parents=True, exist_ok=True)
        self._problem.write_text(reason)
        self._spoken.unlink(missing_ok=True)

    @property
    def _problem(self) -> Path:
        return self.folder / "problem.txt"

    @property
    def _spoken(self) -> Path:
        return self.folder / "has-spoken"


STATUS = SpeakerStatus(Path.home() / "Library" / "Caches" / "agent-voice")
