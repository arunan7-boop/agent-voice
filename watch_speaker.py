"""Runs the speaker in the background and records why it failed, so the next reply can say so.

It also catches the failures speak.py can't report itself, such as uv not managing to install it.
"""

import subprocess
import sys

from speaker_status import STATUS, SpeakerStatus


def watch(speaker: list[str], status: SpeakerStatus) -> None:
    finished = subprocess.run(speaker, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                              stderr=subprocess.PIPE, text=True, errors="replace")
    if finished.returncode:
        errors = [line for line in finished.stderr.splitlines() if line.strip() and not line[0].isspace()]
        status.mark_failed(errors[-1] if errors else f"the speaker stopped with code {finished.returncode}.")


if __name__ == "__main__":
    watch(sys.argv[1:], STATUS)
