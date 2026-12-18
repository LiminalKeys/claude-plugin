"""Unit tests for page-1 preview rendering without optional PDF stacks."""

from __future__ import annotations

import base64
import shutil
from pathlib import Path
from unittest.mock import patch

import pytest

from liminalkeys_sign.pdf_preview import (
    TARGET_PREVIEW_BYTES_NO_PILLOW,
    build_sign_hash_preview_result,
    _pdftoppm_jpeg,
)


def test_placeholder_reports_reason_on_stderr(capsys) -> None:
    result = build_sign_hash_preview_result(
        pdf=None, digest_hex="ab" * 32, log_status=True
    )
    assert result.preview_source == "placeholder"
    err = capsys.readouterr().err
    assert "placeholder" in err
    assert "no PDF path" in err


def test_pdftoppm_jpeg_without_pillow(input_pdf: Path) -> None:
    if not _pdftoppm_available():
        pytest.skip("pdftoppm not installed")
    with patch("liminalkeys_sign.pdf_preview._pillow_available", return_value=False):
        result = build_sign_hash_preview_result(
            pdf=input_pdf,
            digest_hex="cd" * 32,
            document_label="test-doc",
        )
    assert result.preview_source == "page_render"
    raw = base64.standard_b64decode(result.previews[0]["content_base64"])
    assert result.previews[0]["content_type"] == "image/jpeg"
    assert raw[0:3] == b"\xff\xd8\xff"
    assert len(raw) <= TARGET_PREVIEW_BYTES_NO_PILLOW


def test_pdftoppm_jpeg_helper_reads_output(input_pdf: Path) -> None:
    if not _pdftoppm_available():
        pytest.skip("pdftoppm not installed")
    jpeg = _pdftoppm_jpeg(input_pdf, dpi=72, quality=75)
    assert jpeg is not None
    assert jpeg[0:3] == b"\xff\xd8\xff"


def test_missing_pdftoppm_logs_placeholder_reason(capsys, input_pdf: Path) -> None:
    with (
        patch("liminalkeys_sign.pdf_preview.shutil.which", return_value=None),
        patch("liminalkeys_sign.pdf_preview._render_with_pymupdf", return_value=None),
        patch("liminalkeys_sign.pdf_preview._render_with_pypdfium2", return_value=None),
        patch("liminalkeys_sign.pdf_preview._pillow_available", return_value=False),
    ):
        result = build_sign_hash_preview_result(
            pdf=input_pdf,
            digest_hex="ef" * 32,
            log_status=True,
        )
    assert result.preview_source == "placeholder"
    assert "pdftoppm not found" in result.preview_detail
    err = capsys.readouterr().err
    assert "placeholder" in err


def _pdftoppm_available() -> bool:
    return shutil.which("pdftoppm") is not None