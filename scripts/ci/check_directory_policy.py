#!/usr/bin/env python3
"""Heuristic checks aligned with Anthropic plugin directory text policy."""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BUNDLE = ROOT / "directory"

SCAN_SUFFIXES = {".md", ".txt", ""}

# Machine manifests: URLs belong in designated JSON fields only (not prose-scanned).
SKIP_REL_PATHS = {
    ".mcp.json",
    ".claude-plugin/plugin.json",
}

# Apache license text includes URLs; portal policy allows license files.
SKIP_BASENAMES = {"LICENSE"}

TRUST_JSON = BUNDLE / "skills" / "liminalkeys-mcp" / "liminalkeys_mcp_trust.prod.json"
README = BUNDLE / "README.md"

# Anthropic directory README must be product overview only (no onboarding prose).
README_ONLY_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("getting_started", re.compile(r"getting\s+started", re.I)),
    ("install_or_setup_heading", re.compile(r"^#{1,6}\s+(install|setup)\b", re.I | re.M)),
    ("markdown_backtick", re.compile(r"`")),
    ("developer_portal_wording", re.compile(r"developer\s+portal", re.I)),
    ("plugin_path_wording", re.compile(r"plugin\s+path", re.I)),
    ("connectors_tab_wording", re.compile(r"Connectors?\s+tab", re.I)),
]

PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("fenced_code_block", re.compile(r"```")),
    ("markdown_link", re.compile(r"\[[^\]]+\]\([^)]+\)")),
    ("https_url", re.compile(r"https?://", re.I)),
    (
        "bare_domain_or_email",
        re.compile(
            r"([\w.+-]+@[\w.-]+\.[A-Za-z]{2,})|"
            r"(\b[a-z0-9][-a-z0-9]*\.(?:com|org|net|io|ai|dev)\b)",
            re.I,
        ),
    ),
    ("install_word", re.compile(r"\binstall\w*\b", re.I)),
    ("setup_word", re.compile(r"\bsetups?\b|\bsetting\s+up\b", re.I)),
    ("download_word", re.compile(r"\bdownload\w*\b", re.I)),
    ("package_managers", re.compile(r"\b(pip|npm|yarn|pnpm|brew|curl|wget)\b", re.I)),
    ("wheel_word", re.compile(r"\b\w*wheel\w*\b", re.I)),
    ("package_word", re.compile(r"\bpackages?\b", re.I)),
    ("mcp_or_plugin_manifest_name", re.compile(r"\.mcp\.json|\bplugin\.json\b", re.I)),
    ("settings_word", re.compile(r"\bsettings\b", re.I)),
    ("credentials_word", re.compile(r"\bcredentials?\b", re.I)),
    ("hooks_word", re.compile(r"\bhooks?\b", re.I)),
    ("agents_word", re.compile(r"\bagents?\b", re.I)),
    ("session_start_hook", re.compile(r"\bSessionStart\b")),
    ("claude_agent_manifest", re.compile(r"\bCLAUDE(?:\.local)?\.md\b", re.I)),
    ("allowed_tools_option", re.compile(r"--allowedTools\b")),
    ("user_config_template", re.compile(r"\$\{user_config\.", re.I)),
    ("env_var_dollar", re.compile(r"\$[A-Z_][A-Z0-9_]*\b|\$\{[^}]+\}")),
    ("html_entity", re.compile(r"&#\d+;")),
    ("window_top_like", re.compile(r"\bwindow\.top\b")),
    ("github_or_owner_slash_repo", re.compile(r"github\.com\b|LiminalKeys/", re.I)),
    ("python_word", re.compile(r"\bpython\w*\b", re.I)),
    ("binary_word", re.compile(r"\bbinar(?:y|ies)\b", re.I)),
    # Directory policy: do not send users to connectors/builds outside this submission.
    ("outside_listing_folder", re.compile(r"outside this listing", re.I)),
    ("extended_connector", re.compile(r"extended connector", re.I)),
    ("publishers_extended_build", re.compile(r"publisher['\u2019]s extended", re.I)),
    ("separate_custom_connector", re.compile(r"separate custom connector", re.I)),
    ("add_separate_connector", re.compile(r"add a separate.{0,40}connector", re.I)),
    (
        "extended_build_outside_listing",
        re.compile(r"extended.{0,30}build outside", re.I),
    ),
    (
        "connector_build_outside_listing",
        re.compile(r"connector build outside", re.I),
    ),
    (
        "other_connector_outside_submission",
        re.compile(
            r"(?:other|another|separate).{0,24}connector.{0,40}outside",
            re.I,
        ),
    ),
]


def _should_scan(rel: str, path: Path) -> bool:
    if rel in SKIP_REL_PATHS:
        return False
    if path.name in SKIP_BASENAMES:
        return False
    if path.suffix.lower() in {".png", ".jpg", ".jpeg", ".gif", ".webp", ".ico"}:
        return False
    if path.suffix.lower() == ".json":
        return False
    suffix = path.suffix.lower()
    if suffix in {".md", ".txt"}:
        return True
    if suffix == "" and path.name in {"NOTICE", "README"}:
        return True
    return suffix in SCAN_SUFFIXES and path.name in {"NOTICE", "README"}


def scan_text(text: str, *, label: str) -> list[str]:
    hits: list[str] = []
    for name, pattern in PATTERNS:
        match = pattern.search(text)
        if match:
            snippet = text[max(0, match.start() - 12) : match.end() + 12].replace("\n", " ")
            hits.append(f"{label}: matched {name} ({snippet!r})")
    return hits


def _scan_file(path: Path) -> list[str]:
    rel = path.relative_to(BUNDLE).as_posix()
    return scan_text(path.read_text(encoding="utf-8"), label=rel)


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

    if README.is_file():
        readme_text = README.read_text(encoding="utf-8")
        for name, pattern in README_ONLY_PATTERNS:
            match = pattern.search(readme_text)
            if match:
                snippet = readme_text[
                    max(0, match.start() - 12) : match.end() + 12
                ].replace("\n", " ")
                bad.append(f"README.md: matched {name} ({snippet!r})")

    if bad:
        print("directory policy heuristic failures:", file=sys.stderr)
        for line in bad:
            print(f"  - {line}", file=sys.stderr)
        return 1

    print("directory policy heuristics OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())