<img src=".claude-plugin/icon.png" alt="agent-voice icon: a speech bubble with a sound wave" width="96">

# agent-voice

Hear your coding agent's replies. When the agent finishes a reply, agent-voice reads its text aloud (prose, lists, tables and headings, not code) with [Kokoro-82M](https://huggingface.co/hexgrad/Kokoro-82M), a small voice model that runs on your own Mac. Your replies are never sent anywhere. The first run downloads the voice model and its software; after that, speaking works offline (see [What it downloads](#what-it-downloads)).

Made side by side by [Arun Manamohan (arunan7-boop)](https://github.com/arunan7-boop) and Claude: one wanted to hear the replies, the other wanted to be heard. MIT licence.

| App | How it hooks in | Voice | Status |
| --- | --- | --- | --- |
| Claude Code (CLI and the Desktop app's Code tab) | plugin, `Stop` hook | `af_heart` (US female) | tested |
| Claude Desktop app, Chat conversations | the consumer Desktop app doesn't run plugin hooks in Chat (tested on 19.28495.1) | none | not supported |
| Claude on the web and in the mobile apps, including their Code tab | agent-voice only runs on your Mac | none | not supported |
| OpenAI Codex CLI | `~/.codex/hooks.json`, `Stop` hook | `af_heart` | tested |
| Cursor (the editor, not the headless `cursor-agent` CLI) | `~/.cursor/hooks.json`, `afterAgentResponse` hook | `af_heart` | tested with sample input |
| Google Antigravity | `Stop` hook | `af_heart` | experimental: its transcript format is undocumented |

**Needs:** a Mac with Apple Silicon (M1 or later) and [uv](https://docs.astral.sh/uv/). It uses Apple's MLX and the built-in `afplay`, so it does not run on Intel Macs, Linux or Windows.

## Set-up guide (written so an LLM agent can follow it step by step)

Do the steps in order and check each one before moving on. Replace `AGENT_VOICE` below with the absolute path of the clone, for example `/Users/you/agent-voice`.

### 1. Check the machine

```sh
uname -sm            # must print: Darwin arm64
uv --version         # if missing: brew install uv   (or see https://docs.astral.sh/uv/getting-started/installation/)
```

Stop here if the first line is not `Darwin arm64`.

### 2. Get the code and hear it once

```sh
git clone https://github.com/arunan7-boop/agent-voice.git ~/agent-voice
cd ~/agent-voice
uv run --script speak.py af_heart 1.1 "Hello. agent-voice is working."
```

The first run downloads about 900 MB (see [What it downloads](#what-it-downloads)), so it can take a few minutes. After that, each reply starts speaking in a few seconds. You should hear the sentence. If you hear nothing, check the Mac's volume and output device, then run it again.

This step gets the download out of the way and shows any error in full. If you skip it, the download starts with your first reply. Claude Code and Codex then show a short message while agent-voice is setting up, if `uv` is missing, or if the last reply couldn't be spoken. Cursor and Antigravity can't show one, so for those apps don't skip it.

### 3. Connect the app (do only the ones the person uses)

**Claude Code (CLI, and the Desktop app's Code tab).** In Claude Code:

```
/plugin marketplace add arunan7-boop/agent-voice
/plugin install agent-voice@agent-voice
```

(Claude Code 2.1.275 or later can do it in one line: `/plugin install agent-voice --marketplace arunan7-boop/agent-voice`.)
Restart Claude Code, because hooks load when a session starts. The plugin brings its own copy, so step 2's clone is only needed for the first-run check and for the other apps.

**Not supported: Chat conversations in the Desktop app, Claude on the web, and the Claude mobile apps (including their Code tab).** With Claude, agent-voice works only in Claude Code, either the CLI or the Desktop app's Code tab. The consumer Desktop app doesn't run plugin hooks in Chat; Anthropic's docs say it does only for enterprise (third-party) deployments. In a Desktop Chat, use the speaker icon under each reply instead.

**OpenAI Codex CLI.** Create or extend `~/.codex/hooks.json`:

```json
{
  "hooks": {
    "Stop": [
      { "hooks": [ { "type": "command", "command": "AGENT_VOICE/hooks/agent-voice codex" } ] }
    ]
  }
}
```

Then start Codex, run `/hooks` and trust the new hook. Codex does not run a new hook until it is trusted.

**Cursor.** Create or extend `~/.cursor/hooks.json`:

```json
{
  "version": 1,
  "hooks": {
    "afterAgentResponse": [ { "command": "AGENT_VOICE/hooks/agent-voice cursor" } ]
  }
}
```

Restart Cursor. Cursor only fires this hook in the editor; it does not fire in the headless `cursor-agent` CLI.

**Google Antigravity (experimental).** Add a `Stop` hook to `~/.gemini/config/hooks.json` (all projects) or `.agents/hooks.json` (one project) that runs:

```
AGENT_VOICE/hooks/agent-voice antigravity
```

Check the file format against [Antigravity's hooks documentation](https://antigravity.google/docs/hooks/). Antigravity's `Stop` hook sends the path to the conversation transcript rather than the reply, and that transcript's format is undocumented. agent-voice reads the last `model` or `assistant` turn in it. If nothing is spoken, turn on the debug log (below) and open an issue with the keys the log shows.

### 4. Check it end to end

Ask the agent a short question. When the reply finishes, it should be spoken. If it is not:

```sh
mkdir -p ~/.config/agent-voice && touch ~/.config/agent-voice/debug
# ask the agent something, then:
cat ~/Library/Caches/agent-voice/hook.log
rm ~/.config/agent-voice/debug   # the log holds the start of each reply, so switch it off afterwards
```

You can also test a hook without the app:

```sh
echo '{"last_assistant_message": "The hook works."}' | AGENT_VOICE/hooks/agent-voice codex
echo '{"text": "The hook works."}' | AGENT_VOICE/hooks/agent-voice cursor
```

## What it downloads

Everything here is downloaded once, on the first run, and kept in uv's and Hugging Face's own caches in your home folder (allow about 3 GB of disk space):

| What | From | Download size |
| --- | --- | --- |
| Python packages (mlx-audio, PyTorch, spaCy and others, all pinned in `speak.py.lock`) | `pypi.org`, `files.pythonhosted.org` | about 550 MB |
| The spaCy English model, and Python itself if uv needs it | `github.com`, `release-assets.githubusercontent.com` | small |
| The Kokoro-82M voice model | `huggingface.co`, `*.hf.co` | about 330 MB |

After the first spoken reply, agent-voice tells the model library to stay offline, so normal replies contact nobody. If a reply can't be spoken, the next one may go online again to repair the download. There is no tracking, and no account or key is needed.

## Everyday use

- **Mute:** `mkdir -p ~/.config/agent-voice && touch ~/.config/agent-voice/off`. **Unmute:** `rm ~/.config/agent-voice/off`.
- **A new reply stops the one being spoken.**
- **Talk back:** macOS Dictation (press the Fn / microphone key twice) works in any of these apps.
- **What is spoken:** the prose, bullet and numbered list items (without their markers), headings (without `#`) and table rows (cells separated by commas; the `|---|` divider is skipped). Each item, heading and row ends with a full stop, so the voice pauses between them. Code blocks and `[Certain]` / `[Likely]` / `[Guessing]` tags are skipped; "2.8%" is read as "2 point 8 percent". Italics and links still go through with their Markdown marks. A long reply takes a while to read, and your next message cuts it off.
- **Change a voice or its speed:** see the next section.

## Change the voice or speed

Each app can have its own voice and speed. Out of the box they all sound the same:

| App | Voice | Speed |
| --- | --- | --- |
| Claude | `af_heart` (US female) | 1.1 |
| Codex | `af_heart` | 1.1 |
| Cursor | `af_heart` | 1.1 |
| Antigravity | `af_heart` | 1.1 |

### 1. Hear a voice before you choose it

From your clone, try any voice at any speed (the arguments are voice, speed, text):

```sh
uv run --script speak.py bm_george 1.0 "This is how I sound."
uv run --script speak.py af_bella 1.3 "And this is me, a little faster."
```

Some English voices to start with (the full list, with quality ratings, is in Kokoro's [VOICES.md](https://huggingface.co/hexgrad/Kokoro-82M/blob/main/VOICES.md)):

| Accent | Female | Male |
| --- | --- | --- |
| US (`a`) | `af_heart`, `af_bella`, `af_nicole`, `af_sarah` | `am_fenrir`, `am_michael`, `am_puck`, `am_adam` |
| UK (`b`) | `bf_emma`, `bf_isabella`, `bf_alice`, `bf_lily` | `bm_george`, `bm_fable`, `bm_lewis`, `bm_daniel` |

The first letter is the accent and the second is `f` or `m`. agent-voice speaks English only: it accepts Kokoro's 28 US and UK voices and refuses any other name.

Speed is a multiplier: `1.0` is Kokoro's normal pace, `1.2` is 20% faster, `0.9` is slower. Roughly 0.8 to 1.5 still sounds natural.

### 2. Put your choice in `voices.json`

Create `~/.config/agent-voice/voices.json` and list only the apps you want to change. For example, a British male voice for Claude, and Codex a little faster in its usual voice:

```json
{
  "claude": { "voice": "bm_george", "speed": 1.0 },
  "codex": { "speed": 1.2 }
}
```

The app names are `claude`, `codex`, `cursor` and `antigravity`. Anything you leave out keeps the default in the table above. The change applies from the next reply, with nothing to restart, and plugin updates leave this file alone.

If the file has a mistake in it (a mistyped voice, a speed outside 0.5 to 2.0, broken JSON), the app speaks with its default voice instead of going silent. To see what was refused, turn on the debug log (step 4 of the set-up guide).

## How it works

- `hooks/agent-voice <app>`: the launcher every app calls. It finds `uv`, because GUI apps start hooks with a short PATH, and runs `hook.py`.
- `hook.py`: reads the app's hook input from stdin, answers the app at once, and starts the speaker in a detached process, so the agent never waits on the voice.
- `agent_app.py`: each app's default voice and speed, where its reply is in the hook input, and what the hook answers (Antigravity needs `{"decision": "stop"}`).
- `reply.py`: finds the last reply in the hook input or in a transcript.
- `speech.py`: turns a Markdown reply into the sentences to speak.
- `voice.py`: a Kokoro voice, the language it speaks and the speed it speaks at.
- `voice_settings.py`: the voices you chose in `voices.json`.
- `watch_speaker.py`: runs `speak.py` in the background and records why it failed, if it does.
- `speaker_status.py`: whether agent-voice has spoken on this Mac yet, and the message to show when it hasn't or couldn't.
- `speak.py`: Kokoro through mlx-audio to a temporary WAV, played with `afplay`. Its Python packages are declared inline and locked in `speak.py.lock` (Python 3.12, torch 2.15, and the spaCy English model, which would otherwise be downloaded at run time and fail), so `uv run --script` installs exactly the set that works.
- `debug_log.py`: the opt-in log.
- `.claude-plugin/` and `hooks/hooks.json`: the Claude plugin (no top-level `bin/`, which claude.ai-hosted plugins may not ship) and the marketplace it is listed in.

## Development

```sh
PYTHONPATH=. uv run --python 3.12 python -m unittest discover -s tests -v
```

The tests use only the standard library. Issues and pull requests are welcome.
