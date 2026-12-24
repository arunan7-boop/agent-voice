# /// script
# requires-python = "==3.12.*"
# dependencies = [
#     "mlx-audio==0.6.10",
#     "misaki[en]==0.9.4",
#     "torch==2.15.0",  # 2.16 removed torch.jit.script, which Kokoro's pipeline calls
#     # misaki would otherwise download this at run time, which needs pip inside the environment.
#     "en-core-web-sm @ https://github.com/explosion/spacy-models/releases/download/en_core_web_sm-3.8.0/en_core_web_sm-3.8.0-py3-none-any.whl",
# ]
# ///
"""Speaks one piece of text with Kokoro in the given voice, stopping whatever agent-voice was saying.

Try it: uv run --script speak.py af_heart 1.1 "Hello there."
"""

import os
import signal
import subprocess
import sys
import tempfile
from pathlib import Path

from voice import Voice

MODEL = "mlx-community/Kokoro-82M-bf16"
STATE = Path.home() / "Library" / "Caches" / "agent-voice"
PID_FILE = STATE / "speaking.pid"


def stop_previous() -> None:
    """Stops the last speaker, if it is still this tool (a stale pid may now be another program)."""
    try:
        pid = int(PID_FILE.read_text())
        command = subprocess.run(["ps", "-o", "command=", "-p", str(pid)],
                                 capture_output=True, text=True).stdout
        if "speak.py" in command:
            os.killpg(pid, signal.SIGTERM)
    except (OSError, ValueError):
        pass


def main(voice: Voice, speed: float, text: str) -> None:
    STATE.mkdir(parents=True, exist_ok=True)
    stop_previous()
    PID_FILE.write_text(str(os.getpgrp()))
    with tempfile.TemporaryDirectory() as folder:
        subprocess.run(
            [sys.executable, "-m", "mlx_audio.tts.generate", "--model", MODEL, "--text", text,
             "--voice", voice.name, "--speed", str(speed), "--lang_code", voice.language_code,
             "--output_path", folder, "--file_prefix", "reply", "--join_audio"],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=False,
        )
        audio = Path(folder) / "reply.wav"
        if audio.exists():
            subprocess.run(["afplay", str(audio)], check=False)


if __name__ == "__main__":
    main(Voice(sys.argv[1]), float(sys.argv[2]), sys.argv[3])
