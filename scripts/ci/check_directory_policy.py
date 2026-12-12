#!/usr/bin/env python3
"""Heuristic checks for Anthropic plugin directory text policy (commands / URLs / install)."""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BUNDLE = ROOT / "directory"

# Scanned relative to plugin path; skip binary assets and machine-readable manifests
SCAN_SUFFIXES = {".md", ".txt"}
SKIP_BASENAMES = {"LICENSE", "NOTICE"}
SKIP_REL_PREFIXES = (".claude-plugin/",)

PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("shell_or_backtick_command_block", re.compile(r"```(bash|sh|shell)", re.I)),
    ("https_url", re.compile(r"https?://", re.I)),
    ("bare_domain", re.compile(r"\b[\w-]+\.liminalkeys\.com\b", re.I)),
    ("install_word", re.compile(r"\binstall\b", re.I)),
    ("mcp_filename_in_prose", re.compile(r"\.mcp\b", re.I)),
    ("settings_word", re.compile(r"\bsettings\b", re.I)),
    ("credentials_word", re.compile(r"\bcredentials?\b", re.I)),
    ("hooks_word", re.compile(r"\bhooks?\b", re.I)),
    ("agents_word", re.compile(r"\bagents?\b", re.I)),
    ("download_word", re.compile(r"\bdownload\b", re.I)),
    ("pip_or_npm", re.compile(r"\b(pip|npm|yarn|pnpm)\b", re.I)),
    ("env_var_dollar", re.compile(r"\$[A-Z_][A-Z0-9_]*\b")),
    ("json_filename_in_prose", re.compile(r"\b\w+\.json\b", re.I)),
]

TRUST_JSON = BUNDLE / "skills" / "liminalkeys-mcp" / "liminalkeys_mcp_trust.prod.json"


def _should_scan(rel: str, path: Path) -> bool:
    if any(rel.startswith(p) for p in SKIP_REL_PREFIXES):
        return False
    if path.name in SKIP_BASENAMES and path.suffix == "":
        return False
    if path.suffix.lower() not in SCAN_SUFFIXES:
        return False
    return True


def _scan_file(path: Path) -> list[str]:
    rel = path.relative_to(BUNDLE).as_posix()
    text = path.read_text(encoding="utf-8")
    hits: list[str] = []
    for label, pattern in PATTERNS:
        if pattern.search(text):
            hits.append(f"{rel}: matched {label}")
    return hits


def main() -> int:
    if not BUNDLE.is_dir():
        print("missing directory/ bundle", file=sys.stderr)
        return 1

    bad: list[str] = []
    if TRUST_JSON.is_file():
        bad.append(
            f"{TRUST_JSON.relative_to(BUNDLE).as_posix()}: "
            "trust prod file must not ship in directory bundle (use liminalkeys-mcp-keys.json only)"
        )

    for path in sorted(BUNDLE.rglob("*")):
        if not path.is_file():
            continue
        rel = path.relative_to(BUNDLE).as_posix()
        if not _should_scan(rel, path):
            continue
        bad.extend(_scan_file(path))

    if bad:
        print("directory policy heuristic failures:", file=sys.stderr)
        for line in bad:
            print(f"  - {line}", file=sys.stderr)
        return 1

    print("directory policy heuristics OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())