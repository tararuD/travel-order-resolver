"""Read and write numbered lines, shared by the two command line scripts."""

import sys
import urllib.request
from pathlib import Path

DOWNLOAD_TIMEOUT = 30


def read_lines(source: str) -> list[str]:
    """Read a file, a URL, or stdin when the source is "-"."""
    if source == "-":
        content = sys.stdin.buffer.read().decode("utf-8", errors="replace")
    elif source.startswith(("http://", "https://")):
        with urllib.request.urlopen(source, timeout=DOWNLOAD_TIMEOUT) as response:
            content = response.read().decode("utf-8", errors="replace")
    else:
        content = Path(source).read_text(encoding="utf-8", errors="replace")

    return [line.strip() for line in content.splitlines() if line.strip()]


def split_id_and_sentence(line: str) -> tuple[str | None, str]:
    """Cut at the first comma only, the sentence may contain others."""
    line_id, comma, sentence = line.partition(",")
    if not comma:
        return None, line.strip()
    return line_id.strip(), sentence.strip()


def write_lines(lines: list[str], output: str | None) -> None:
    """Write to a file, or to the screen if none is given."""
    text = "\n".join(lines)
    if output:
        Path(output).write_text(text + "\n", encoding="utf-8")
        print(f"{len(lines)} lines written to {output}", file=sys.stderr)
    else:
        sys.stdout.reconfigure(encoding="utf-8")
        print(text)
