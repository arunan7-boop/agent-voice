# /// script
# requires-python = ">=3.12"
# dependencies = []
# ///
"""agent-voice hook: speaks the prose of an agent app's last reply with Kokoro, on a Mac.

Made side by side by Arun Manamohan (arunan7-boop) and Claude. MIT licence.
https://github.com/arunan7-boop/agent-voice

Run as `hooks/agent-voice <app>`, where app is claude, codex, cursor or antigravity, with the app's
hook input as JSON on stdin. It returns at once: the speaking happens in a detached process, so
the app never waits on it, and a new reply stops the one still being spoken.
Voices: ~/.config/agent-voice/voices.json. Mute: create ~/.config/agent-voice/off. Debug log: create ~/.config/agent-voice/debug.
"""

import json
import shutil
import subprocess
import sys
from pathlib import Path

from agent_app import AgentApp
from debug_log import DebugLog
from speaker_status import STATUS
from speech import speech_text
from voice_settings import VoiceSettings

HERE = Path(__file__).resolve().parent
SETTINGS = Path.home() / ".config" / "agent-voice"
LOG = DebugLog(switch=SETTINGS / "debug",
               file=Path.home() / "Library" / "Caches" / "agent-voice" / "hook.log")


def main() -> None:
    app = AgentApp.named(sys.argv[1] if len(sys.argv) > 1 else "claude")
    muted = (SETTINGS / "off").exists()
    answer = app.answer_with("" if muted else STATUS.notice)
    if answer:
        print(answer)
    if muted:
        return
    try:
        hook_input = json.load(sys.stdin)
        LOG.write(f"{app.value} input keys: {sorted(hook_input)}")
        text = speech_text(app.reply_in(hook_input))
    except (OSError, ValueError, KeyError) as error:
        LOG.write(f"{app.value} no reply: {error!r}")
        return
    LOG.write(f"{app.value} speaking {len(text)} characters: {text[:60]!r}")
    if not text.strip():
        return
    style = VoiceSettings(SETTINGS / "voices.json", LOG).style_for(app)
    subprocess.Popen(
        [sys.executable, str(HERE / "watch_speaker.py"),
         shutil.which("uv") or "uv", "run", "--quiet", "--script", str(HERE / "speak.py"),
         style.voice.name, str(style.speed), text],
        stdin=subprocess.DEVNULL,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        start_new_session=True,
    )


if __name__ == "__main__":
    main()
