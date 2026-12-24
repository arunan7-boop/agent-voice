"""Finds an agent app's last reply in the input its hook receives, or in its transcript."""

import json


def last_reply(hook_input: dict) -> str:
    if hook_input.get("last_assistant_message"):
        return hook_input["last_assistant_message"]
    reply = ""
    with open(hook_input["transcript_path"]) as transcript:
        for line in transcript:
            entry = json.loads(line)
            if entry.get("type") != "assistant":
                continue
            for block in entry["message"]["content"]:
                if block.get("type") == "text":
                    reply = block["text"]
    return reply


def last_model_turn(transcript_path: str) -> str:
    """Antigravity's last reply: its hook sends only the transcript, whose format is undocumented."""
    reply = ""
    with open(transcript_path) as transcript:
        for line in transcript:
            entry = json.loads(line)
            if entry.get("role") not in ("model", "assistant"):
                continue
            if isinstance(entry.get("content"), str):
                reply = entry["content"]
            else:
                reply = "".join(part.get("text", "") for part in entry.get("parts", []))
    return reply
