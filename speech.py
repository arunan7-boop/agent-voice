"""Turns a Markdown reply from Claude Code into the short text Kokoro speaks."""

import re

LIST_MARKER = re.compile(r"^([-*•]|\d+\.|#+)\s+")
TABLE_DIVIDER = re.compile(r"\|[-:| ]*")
CLOSING_PUNCTUATION = (".", "!", "?", ":")


def speech_text(reply: str) -> str:
    plain = re.sub(r"```.*?```\s*", "", reply, flags=re.DOTALL)
    plain = re.sub(r"\*\*(.+?)\*\*", r"\1", plain)
    plain = plain.replace("`", "")
    plain = re.sub(r"\s*\[(Certain|Likely|Guessing)[^\]]*\]", "", plain)
    plain = re.sub(r"(\d)\.(\d)", r"\1 point \2", plain)
    plain = plain.replace("%", " percent")
    return " ".join(spoken for spoken in map(spoken_line, plain.splitlines()) if spoken)


def spoken_line(line: str) -> str:
    """One line as Kokoro says it: list, heading and table marks gone, each ending in a pause."""
    line = line.strip()
    if TABLE_DIVIDER.fullmatch(line):
        return ""
    spoken = LIST_MARKER.sub("", line)
    if line.startswith("|"):
        spoken = ", ".join(cell.strip() for cell in line.strip("|").split("|") if cell.strip())
    if spoken != line and not spoken.endswith(CLOSING_PUNCTUATION):
        spoken += "."
    return spoken
