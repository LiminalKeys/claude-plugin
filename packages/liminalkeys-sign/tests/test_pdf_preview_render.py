"""Unit tests for page-1 preview rendering without optional PDF stacks."""

from __future__ import annotations

import base64
import shutil
from pathlib import Path
import subprocess
from unittest.mock import patch

import pytest

from liminalkeys_sign.pdf_preview import (
    MAX_SIGN_HASH_PREVIEW_BYTES,
    TARGET_PREVIEW_BYTES_NO_PILLOW,
    _fit_preview_under_limit,
    _pdftoppm_jpeg,
    _valid_encoded_image,
    build_sign_hash_preview_result,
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


def _synthetic_jpeg(num_bytes: int) -> bytes:
    assert num_bytes >= 6
    return b"\xff\xd8\xff\xe0" + b"\x01" * (num_bytes - 6) + b"\xff\xd9"


def test_fit_preview_under_limit_never_slices_oversized_body() -> None:
    huge = _synthetic_jpeg(MAX_SIGN_HASH_PREVIEW_BYTES + 10_000)
    fitted = _fit_preview_under_limit(huge, "image/jpeg", raw_png=None)
    assert fitted is None


def test_oversized_jpeg_falls_back_to_valid_placeholder(capsys, input_pdf: Path) -> None:
    huge = _synthetic_jpeg(MAX_SIGN_HASH_PREVIEW_BYTES + 50_000)

    def _always_huge(*_args, **_kwargs):
        return huge

    with (
        patch("liminalkeys_sign.pdf_preview._pillow_available", return_value=False),
        patch("liminalkeys_sign.pdf_preview._pdftoppm_jpeg", side_effect=_always_huge),
        patch("liminalkeys_sign.pdf_preview._pdftoppm_png", return_value=None),
        patch("liminalkeys_sign.pdf_preview._render_with_pymupdf", return_value=None),
        patch("liminalkeys_sign.pdf_preview._render_with_pypdfium2", return_value=None),
    ):
        result = build_sign_hash_preview_result(
            pdf=input_pdf,
            digest_hex="aa" * 32,
            log_status=True,
        )

    assert result.preview_source == "placeholder"
    assert "1 MiB" in result.preview_detail
    raw = base64.standard_b64decode(result.previews[0]["content_base64"])
    assert _valid_encoded_image(raw, "image/png")
    assert raw.endswith(b"IEND\xaeB`\x82")
    assert len(raw) < MAX_SIGN_HASH_PREVIEW_BYTES
    err = capsys.readouterr().err
    assert "placeholder" in err
    assert huge[: MAX_SIGN_HASH_PREVIEW_BYTES] != raw


def test_pdftoppm_timeout_treated_as_render_failure(input_pdf: Path) -> None:
    with (
        patch("liminalkeys_sign.pdf_preview._pillow_available", return_value=False),
        patch(
            "liminalkeys_sign.pdf_preview.subprocess.run",
            side_effect=subprocess.TimeoutExpired(cmd=["pdftoppm"], timeout=30),
        ),
        patch("liminalkeys_sign.pdf_preview._render_with_pymupdf", return_value=None),
        patch("liminalkeys_sign.pdf_preview._render_with_pypdfium2", return_value=None),
    ):
        result = build_sign_hash_preview_result(
            pdf=input_pdf,
            digest_hex="bb" * 32,
            log_status=False,
        )
    assert result.preview_source == "placeholder"


def test_pymupdf_renderer_reported_in_detail(input_pdf: Path) -> None:
    small = _synthetic_jpeg(4096)

    with (
        patch("liminalkeys_sign.pdf_preview._pillow_available", return_value=False),
        patch("liminalkeys_sign.pdf_preview._pdftoppm_jpeg", return_value=None),
        patch("liminalkeys_sign.pdf_preview._pdftoppm_png", return_value=None),
        patch("liminalkeys_sign.pdf_preview._render_with_pymupdf", return_value=small),
        patch("liminalkeys_sign.pdf_preview._render_with_pypdfium2", return_value=None),
    ):
        result = build_sign_hash_preview_result(
            pdf=input_pdf,
            digest_hex="cc" * 32,
        )
    assert result.preview_source == "page_render"
    assert "PyMuPDF" in result.preview_detail