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


def test_script_module_exits_zero_from_subprocess() -> None:
    proc = subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "ci" / "check_directory_policy.py")],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    assert proc.returncode == 0, proc.stderr
    assert "OK" in proc.stdout