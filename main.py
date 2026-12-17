#!/usr/bin/env python3
"""Houseplant's One-Line Complaint: Comedy Sprint.

Writes one dry, thirsty houseplant complaint to entry.txt (UTF-8,
1-160 characters) plus a small dossier.json, in every output
directory the sandbox might look at. No network, no dependencies.
"""

import json
import os
from pathlib import Path

# Final line: seven dry days, one hydrated group chat, zero mercy.
ENTRY = (
    "Seven days, no water: you kept the group chat hydrated "
    "while I collected dust and rehearsed my funeral pose."
)

TITLE = "Houseplant's One-Line Complaint"


def output_dirs():
    """Collect the distinct directories that should receive output.

    MAKEFUN_OUTPUT_DIR may point at the output directory itself or at
    a parent that holds an ``output`` subdirectory, so honour both
    readings; /output is always written as well. Duplicates (after
    resolving) are dropped so each place is written once.
    """
    dirs = []
    env = os.environ.get("MAKEFUN_OUTPUT_DIR", "").strip()
    if env:
        base = Path(env)
        if base.name == "output":
            dirs.append(base)
        else:
            dirs.append(base / "output")
            dirs.append(base)
    dirs.append(Path("/output"))

    seen = set()
    unique = []
    for directory in dirs:
        try:
            key = str(directory.resolve())
        except OSError:
            key = str(directory)
        if key not in seen:
            seen.add(key)
            unique.append(directory)
    return unique


def check_entry(text):
    """Refuse anything the one-line rules would reject."""
    if not text.strip():
        raise ValueError("entry must not be blank")
    if "\n" in text or "\r" in text:
        raise ValueError("entry must be a single line")
    if not 1 <= len(text) <= 160:
        raise ValueError("entry must be 1-160 characters")
    return text


def write_outputs(text):
    """Write entry.txt and dossier.json into each output directory."""
    dossier = {
        "title": TITLE,
        "entry": text,
        "entry_characters": len(text),
        "entry_bytes_utf8": len(text.encode("utf-8")),
        "entry_words": len(text.split()),
        "format": "one line, UTF-8, 1-160 characters",
    }
    written = []
    for directory in output_dirs():
        try:
            directory.mkdir(parents=True, exist_ok=True)
            (directory / "entry.txt").write_text(text, encoding="utf-8")
            (directory / "dossier.json").write_text(
                json.dumps(dossier, ensure_ascii=False, indent=2) + "\n",
                encoding="utf-8",
            )
            written.append(str(directory))
        except OSError:
            # /output may be read-only outside the sandbox; the other
            # locations still count, so keep going.
            continue
    if not written:
        raise OSError("could not write to any output directory")
    return written


def main():
    line = check_entry(ENTRY)
    write_outputs(line)
    print(line)


if __name__ == "__main__":
    main()
