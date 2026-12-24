"""A log of what each hook run receives and speaks, kept only while debugging is switched on."""

import time
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class DebugLog:
    switch: Path
    file: Path

    def write(self, line: str) -> None:
        if not self.switch.exists():
            return
        self.file.parent.mkdir(parents=True, exist_ok=True)
        with self.file.open("a") as log:
            log.write(f"{time.strftime('%H:%M:%S')} {line}\n")
