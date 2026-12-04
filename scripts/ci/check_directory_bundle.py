#!/usr/bin/env python3
"""Ensure directory/ plugin bundle only contains non-verified-allowed file types."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BUNDLE = ROOT / "directory"

ALLOWED_SUFFIXES = {
    ".md",
    ".txt",
    ".json",
    ".yaml",
    ".yml",
    ".png",
    ".jpg",
    ".jpeg",
    ".gif",
    ".webp",
    ".ico",
}

ALLOWED_BASENAMES = {"LICENSE", "NOTICE", "README", "readme"}

FORBIDDEN_NAMES = {"agents.md", "claude.md", "claude.local.md"}


def main() -> int:
    if not (BUNDLE / ".claude-plugin" / "plugin.json").is_file():
        print("missing directory/.claude-plugin/plugin.json", file=sys.stderr)
        return 1

    bad: list[str] = []
    for path in sorted(BUNDLE.rglob("*")):
        if path.is_dir():
            continue
        rel = path.relative_to(BUNDLE).as_posix()
        base = path.name
        low = base.lower()
        if low in FORBIDDEN_NAMES:
            bad.append(f"{rel}: forbidden agent manifest name")
            continue
        if path.suffix.lower() in ALLOWED_SUFFIXES:
            continue
        stem = path.stem
        if base in ALLOWED_BASENAMES or stem in ALLOWED_BASENAMES:
            continue
        bad.append(f"{rel}: extension {path.suffix!r} not in directory allowlist")

    if bad:
        print("directory bundle compliance errors:", file=sys.stderr)
        for line in bad:
            print(f"  - {line}", file=sys.stderr)
        return 1

    print(f"directory bundle OK ({sum(1 for p in BUNDLE.rglob('*') if p.is_file())} files)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())