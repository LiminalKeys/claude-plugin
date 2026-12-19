from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import check_directory_policy as policy

ROOT = Path(__file__).resolve().parents[3]
BUNDLE = ROOT / "directory"


def test_live_directory_bundle_passes_policy() -> None:
    assert BUNDLE.is_dir()
    assert policy.main() == 0


def test_install_word_detected_in_scan_text() -> None:
    text = "Run the installer after installation completes.\n"
    hits = policy.scan_text(text, label="sample")
    assert any("install_word" in h for h in hits)


def test_fenced_code_block_detected() -> None:
    text = 'Example:\n```json\n{"a": 1}\n```\n'
    hits = policy.scan_text(text, label="sample")
    assert any("fenced_code_block" in h for h in hits)


def test_markdown_link_detected() -> None:
    text = "See [docs](https://example.com/page) for details.\n"
    hits = policy.scan_text(text, label="sample")
    assert any("markdown_link" in h for h in hits)


def test_bare_domain_detected_without_host_allowlist() -> None:
    text = "Data is sent to mcp.liminalkeys.com for approval.\n"
    hits = policy.scan_text(text, label="sample")
    assert any("bare_domain_or_email" in h for h in hits)


def test_extended_connector_outside_listing_detected() -> None:
    text = (
        "use the publisher's extended connector build outside this listing folder "
        "or contact support for that path.\n"
    )
    hits = policy.scan_text(text, label="sample")
    assert any("extended_connector" in h for h in hits)
    assert any("outside_listing_folder" in h for h in hits)


def test_bundled_mcp_connector_in_skill_description_allowed() -> None:
    text = (
        "Sign digests via the bundled MCP connector. Hash-only by default.\n"
    )
    hits = policy.scan_text(text, label="sample")
    assert not any("extended_connector" in h for h in hits)
    assert not any("outside_listing_folder" in h for h in hits)


def test_script_module_exits_zero_from_subprocess() -> None:
    proc = subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "ci" / "check_directory_policy.py")],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    assert proc.returncode == 0, proc.stderr
    assert "OK" in proc.stdout