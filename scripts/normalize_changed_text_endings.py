"""Restore HEAD's newline style for currently modified tracked text only.

Reads only this repository's working files and Git objects. It does not stage,
commit, alter Git refs, or touch untracked files, images, or other projects.
"""
from __future__ import annotations

import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ALLOWED_SUFFIXES = {".json", ".csv", ".md", ".py"}


def git(*args):
    return subprocess.run(["git", *args], cwd=ROOT, check=True, capture_output=True).stdout


def main():
    names = [value.decode("utf-8") for value in git("diff", "--name-only", "-z").split(b"\0") if value]
    changed = []
    skipped = []
    for name in names:
        path = (ROOT / name).resolve()
        if not path.is_relative_to(ROOT):
            raise ValueError(f"Changed path escapes project: {name}")
        if path.suffix.lower() not in ALLOWED_SUFFIXES or not path.is_file():
            continue
        # git diff --name-only excludes untracked files; git show also requires
        # an existing HEAD version, so newly added/staged paths are skipped.
        result = subprocess.run(["git", "show", f"HEAD:{name}"], cwd=ROOT, capture_output=True, check=False)
        if result.returncode:
            skipped.append({"file": name, "reason": "No HEAD file"})
            continue
        baseline = result.stdout
        current = path.read_bytes()
        if b"\0" in baseline or b"\0" in current:
            skipped.append({"file": name, "reason": "Binary content"})
            continue
        crlf = baseline.count(b"\r\n")
        lf = baseline.count(b"\n") - crlf
        if not (crlf or lf):
            continue
        ending = b"\r\n" if crlf > lf else b"\n"
        normalized = current.replace(b"\r\n", b"\n").replace(b"\n", ending)
        if normalized != current:
            # The UTF-8 bytes, including any BOM, remain byte-identical apart
            # from newline sequences. No text parsing or reserialization.
            assert normalized.replace(b"\r\n", b"\n") == current.replace(b"\r\n", b"\n")
            path.write_bytes(normalized)
            changed.append({"file": name, "lineEnding": "CRLF" if ending == b"\r\n" else "LF"})
    print(json.dumps({"normalized": changed, "skipped": skipped, "trackedDiffNames": len(names)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
