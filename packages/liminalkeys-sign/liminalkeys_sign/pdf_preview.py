"""Render a small first-page preview for sign_hash approval flows."""

from __future__ import annotations

import base64
import io
import shutil
import subprocess
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path

from liminalkeys_sign.approval_preview import grayscale_png_bytes

# MCP and approvals API allow up to 1 MiB decoded; agents should still prefer compact JPEG/WebP.
MAX_SIGN_HASH_PREVIEW_BYTES = 1024 * 1024
TARGET_PREVIEW_BYTES = 30 * 1024
TARGET_PREVIEW_BYTES_NO_PILLOW = 120 * 1024
DEFAULT_MAX_EDGE = 1000
DEFAULT_WEBP_QUALITY = 78
DEFAULT_JPEG_QUALITY = 82
RENDER_DPI = 110
FALLBACK_MAX_EDGE = 640
FALLBACK_WEBP_QUALITY = 62
PDFTOPPM_TIMEOUT_SEC = 30


@dataclass(frozen=True)
class PreviewBuildResult:
    previews: list[dict[str, str]]
    preview_source: str
    preview_detail: str


@dataclass(frozen=True)
class _RenderedImage:
    body: bytes
    content_type: str
    detail: str


def _encode_preview_bytes(data: bytes, *, content_type: str) -> dict[str, str]:
    return {
        "content_type": content_type,
        "content_base64": base64.standard_b64encode(data).decode("ascii"),
    }


def _valid_encoded_image(body: bytes, content_type: str) -> bool:
    if content_type == "image/jpeg":
        return body.startswith(b"\xff\xd8\xff") and body.endswith(b"\xff\xd9")
    if content_type == "image/png":
        return body.startswith(b"\x89PNG\r\n\x1a\n") and body.endswith(b"IEND\xaeB`\x82")
    if content_type == "image/webp":
        return body.startswith(b"RIFF") and len(body) >= 12 and body[8:12] == b"WEBP"
    return False


def _within_mcp_limit(body: bytes) -> bool:
    return len(body) <= MAX_SIGN_HASH_PREVIEW_BYTES


def _pdftoppm_run(
    pdf: Path,
    *,
    image_format: str,
    dpi: int | None = None,
    scale_to: int | None = None,
    jpeg_quality: int | None = None,
) -> bytes | None:
    if not shutil.which("pdftoppm"):
        return None
    with tempfile.TemporaryDirectory(prefix="lk-preview-") as tmp:
        prefix = Path(tmp) / "page"
        cmd: list[str] = [
            "pdftoppm",
            f"-{image_format}",
            "-singlefile",
            "-f",
            "1",
            "-l",
            "1",
        ]
        if scale_to is not None:
            cmd.extend(["-scale-to", str(scale_to)])
        elif dpi is not None:
            cmd.extend(["-r", str(dpi)])
        else:
            cmd.extend(["-r", str(RENDER_DPI)])
        if image_format == "jpeg" and jpeg_quality is not None:
            cmd.extend(["-jpegopt", f"quality={jpeg_quality}"])
        cmd.extend([str(pdf), str(prefix)])
        try:
            proc = subprocess.run(
                cmd,
                capture_output=True,
                check=False,
                timeout=PDFTOPPM_TIMEOUT_SEC,
            )
        except (OSError, subprocess.TimeoutExpired):
            return None
        if proc.returncode != 0:
            return None
        ext = ".png" if image_format == "png" else ".jpg"
        out_path = prefix.with_suffix(ext)
        if not out_path.is_file():
            return None
        return out_path.read_bytes()


def _pdftoppm_png(
    pdf: Path, *, dpi: int | None = None, scale_to: int | None = None
) -> bytes | None:
    return _pdftoppm_run(pdf, image_format="png", dpi=dpi, scale_to=scale_to)


def _pdftoppm_jpeg(
    pdf: Path,
    *,
    dpi: int | None = None,
    scale_to: int | None = None,
    quality: int,
) -> bytes | None:
    return _pdftoppm_run(
        pdf,
        image_format="jpeg",
        dpi=dpi,
        scale_to=scale_to,
        jpeg_quality=quality,
    )


def _render_with_pymupdf(pdf: Path, *, scale: float, jpeg_quality: int) -> bytes | None:
    try:
        import fitz  # PyMuPDF
    except ImportError:
        return None
    try:
        doc = fitz.open(str(pdf))
        if doc.page_count < 1:
            doc.close()
            return None
        page = doc[0]
        pix = page.get_pixmap(matrix=fitz.Matrix(scale, scale))
        doc.close()
        return pix.tobytes("jpeg", jpg_quality=jpeg_quality)
    except Exception:
        return None


def _render_with_pypdfium2(pdf: Path, *, scale: float, jpeg_quality: int) -> bytes | None:
    try:
        import pypdfium2 as pdfium
    except ImportError:
        return None
    try:
        doc = pdfium.PdfDocument(str(pdf))
        if len(doc) < 1:
            doc.close()
            return None
        page = doc[0]
        bitmap = page.render(scale=scale)
        doc.close()
        if hasattr(bitmap, "to_jpeg"):
            return bitmap.to_jpeg(jpeg_quality)
        if hasattr(bitmap, "to_pil"):
            try:
                from PIL import Image  # noqa: PLC0415
            except ImportError:
                return None
            with bitmap.to_pil() as img:
                rgb = img.convert("RGB")
                buf = io.BytesIO()
                rgb.save(buf, format="JPEG", quality=jpeg_quality, optimize=True)
                return buf.getvalue()
        return None
    except Exception:
        return None


def _pillow_available() -> bool:
    try:
        import PIL  # noqa: F401, PLC0415
    except ImportError:
        return False
    return True


def _shrink_image(
    png_bytes: bytes,
    *,
    max_edge: int = DEFAULT_MAX_EDGE,
    webp_quality: int = DEFAULT_WEBP_QUALITY,
    jpeg_quality: int = DEFAULT_JPEG_QUALITY,
) -> tuple[bytes, str]:
    try:
        from PIL import Image  # pillow bundled in skill wheels
    except ImportError:
        return png_bytes, "image/png"

    with Image.open(io.BytesIO(png_bytes)) as img:
        img = img.convert("RGB")
        img.thumbnail((max_edge, max_edge), Image.Resampling.LANCZOS)
        webp_buf = io.BytesIO()
        img.save(webp_buf, format="WEBP", quality=webp_quality, method=6)
        webp = webp_buf.getvalue()
        if len(webp) <= TARGET_PREVIEW_BYTES:
            return webp, "image/webp"
        jpeg_buf = io.BytesIO()
        img.save(jpeg_buf, format="JPEG", quality=jpeg_quality, optimize=True, progressive=True)
        jpeg = jpeg_buf.getvalue()
        if len(jpeg) <= len(webp):
            return jpeg, "image/jpeg"
        return webp, "image/webp"


def _fit_preview_under_limit(body: bytes, content_type: str, *, raw_png: bytes | None) -> tuple[bytes, str] | None:
    """Return encoded preview bytes within MCP limit, or None (never slice image bytes)."""
    target = TARGET_PREVIEW_BYTES if _pillow_available() else TARGET_PREVIEW_BYTES_NO_PILLOW
    if _within_mcp_limit(body) and len(body) <= target:
        return body, content_type
    if raw_png is None:
        if _within_mcp_limit(body):
            return body, content_type
        return None

    for edge, webp_q, jpeg_q in (
        (FALLBACK_MAX_EDGE, FALLBACK_WEBP_QUALITY, 72),
        (480, 52, 65),
        (360, 42, 55),
        (240, 35, 48),
        (180, 30, 42),
        (120, 25, 35),
    ):
        body, content_type = _shrink_image(
            raw_png, max_edge=edge, webp_quality=webp_q, jpeg_quality=jpeg_q
        )
        if _within_mcp_limit(body):
            return body, content_type

    return None


def _accept_rendered(body: bytes, content_type: str, detail: str) -> PreviewBuildResult | None:
    if not _valid_encoded_image(body, content_type):
        return None
    if not _within_mcp_limit(body):
        return None
    return PreviewBuildResult(
        previews=[_encode_preview_bytes(body, content_type=content_type)],
        preview_source="page_render",
        preview_detail=detail,
    )


def _jpeg_without_pillow(pdf: Path) -> tuple[_RenderedImage | None, bool]:
    """Return (best render under MCP limit, saw_valid_but_over_limit)."""
    best: _RenderedImage | None = None
    saw_over_limit = False

    for scale_to in (1400, 1200, 960, 720, 540, 400, 320, 240, 180, 120):
        for quality in (75, 68, 60, 52, 45, 38, 30):
            jpeg = _pdftoppm_jpeg(pdf, scale_to=scale_to, quality=quality)
            if not jpeg or not _valid_encoded_image(jpeg, "image/jpeg"):
                continue
            if not _within_mcp_limit(jpeg):
                saw_over_limit = True
                continue
            detail = (
                f"page 1 via pdftoppm JPEG (scale-to={scale_to}, q={quality}, {len(jpeg)} bytes)"
            )
            if len(jpeg) <= TARGET_PREVIEW_BYTES_NO_PILLOW:
                return _RenderedImage(jpeg, "image/jpeg", detail), saw_over_limit
            if best is None or len(jpeg) < len(best.body):
                best = _RenderedImage(jpeg, "image/jpeg", detail)
    if best is not None:
        return best, saw_over_limit

    for dpi in (RENDER_DPI, 96, 80, 72, 56, 48, 36):
        for quality in (75, 68, 60, 52, 45, 38):
            jpeg = _pdftoppm_jpeg(pdf, dpi=dpi, quality=quality)
            if not jpeg or not _valid_encoded_image(jpeg, "image/jpeg"):
                continue
            if not _within_mcp_limit(jpeg):
                saw_over_limit = True
                continue
            detail = f"page 1 via pdftoppm JPEG (dpi={dpi}, q={quality}, {len(jpeg)} bytes)"
            if len(jpeg) <= TARGET_PREVIEW_BYTES_NO_PILLOW:
                return _RenderedImage(jpeg, "image/jpeg", detail), saw_over_limit
            if best is None or len(jpeg) < len(best.body):
                best = _RenderedImage(jpeg, "image/jpeg", detail)
    if best is not None:
        return best, saw_over_limit

    for scale, quality in ((1.5, 75), (1.25, 70), (1.0, 65), (0.85, 58), (0.7, 50), (0.55, 42)):
        for name, render in (("PyMuPDF", _render_with_pymupdf), ("pypdfium2", _render_with_pypdfium2)):
            jpeg = render(pdf, scale=scale, jpeg_quality=quality)
            if not jpeg or not _valid_encoded_image(jpeg, "image/jpeg"):
                continue
            if not _within_mcp_limit(jpeg):
                saw_over_limit = True
                continue
            detail = (
                f"page 1 via {name} (image/jpeg, scale={scale}, q={quality}, {len(jpeg)} bytes)"
            )
            if len(jpeg) <= TARGET_PREVIEW_BYTES_NO_PILLOW:
                return _RenderedImage(jpeg, "image/jpeg", detail), saw_over_limit
            if best is None or len(jpeg) < len(best.body):
                best = _RenderedImage(jpeg, "image/jpeg", detail)
    return best, saw_over_limit


def _render_page1(pdf: Path) -> tuple[PreviewBuildResult | None, str | None]:
    """Return (preview, failure_reason). failure_reason is set when render could not fit under 1 MiB."""
    over_limit_reason = (
        "page-1 render exceeded 1 MiB MCP limit after downscaling "
        "(placeholder substituted; never truncating encoded image bytes)"
    )

    if _pillow_available():
        for scale_to in (None, 960, 640, 480):
            raw_png = _pdftoppm_png(pdf, scale_to=scale_to) if scale_to else _pdftoppm_png(pdf)
            if not raw_png:
                continue
            body, content_type = _shrink_image(raw_png)
            fitted = _fit_preview_under_limit(body, content_type, raw_png=raw_png)
            if fitted is None:
                continue
            body, content_type = fitted
            scale_note = f", scale-to={scale_to}" if scale_to else ""
            detail = f"page 1 via pdftoppm + Pillow{scale_note} ({content_type}, {len(body)} bytes)"
            accepted = _accept_rendered(body, content_type, detail)
            if accepted is not None:
                return accepted, None

        for scale, quality in ((RENDER_DPI / 72, 78), (96 / 72, 72), (72 / 72, 68), (0.6, 58)):
            for name, render in (("PyMuPDF", _render_with_pymupdf), ("pypdfium2", _render_with_pypdfium2)):
                jpeg = render(pdf, scale=scale, jpeg_quality=quality)
                if not jpeg:
                    continue
                body, content_type = _shrink_image(jpeg)
                fitted = _fit_preview_under_limit(body, content_type, raw_png=jpeg)
                if fitted is None:
                    continue
                body, content_type = fitted
                detail = f"page 1 via {name} + Pillow ({content_type}, {len(body)} bytes)"
                accepted = _accept_rendered(body, content_type, detail)
                if accepted is not None:
                    return accepted, None

        return None, over_limit_reason

    rendered, saw_over_limit = _jpeg_without_pillow(pdf)
    if rendered is not None:
        accepted = _accept_rendered(rendered.body, rendered.content_type, rendered.detail)
        if accepted is not None:
            return accepted, None

    for scale_to in (960, 640, 480, 320, 240):
        raw_png = _pdftoppm_png(pdf, scale_to=scale_to)
        if not raw_png:
            continue
        if not _valid_encoded_image(raw_png, "image/png"):
            continue
        if not _within_mcp_limit(raw_png):
            saw_over_limit = True
            continue
        detail = (
            f"page 1 via pdftoppm PNG (scale-to={scale_to}, {len(raw_png)} bytes; "
            "install Pillow for smaller WebP/JPEG)"
        )
        accepted = _accept_rendered(raw_png, "image/png", detail)
        if accepted is not None:
            return accepted, None

    if saw_over_limit:
        return None, over_limit_reason
    return None, None


def build_sign_hash_previews(
    *,
    pdf: Path | None,
    digest_hex: str,
    document_label: str | None = None,
    log_status: bool = False,
) -> list[dict[str, str]]:
    """Return exactly one preview item sized for MCP sign_hash (decoded ≤ 1 MiB, prefer ~30–120 KiB)."""
    result = build_sign_hash_preview_result(
        pdf=pdf, digest_hex=digest_hex, document_label=document_label, log_status=log_status
    )
    return result.previews


def build_sign_hash_preview_result(
    *,
    pdf: Path | None,
    digest_hex: str,
    document_label: str | None = None,
    log_status: bool = False,
) -> PreviewBuildResult:
    if pdf is not None and pdf.is_file():
        rendered, failure_reason = _render_page1(pdf)
        if rendered is not None:
            if log_status:
                print(
                    f"approval preview: {rendered.preview_source} — {rendered.preview_detail}",
                    file=sys.stderr,
                )
            return rendered
        if failure_reason:
            if log_status:
                print(f"approval preview: placeholder — {failure_reason}", file=sys.stderr)
            return PreviewBuildResult(
                previews=[_placeholder_preview(digest_hex=digest_hex, document_label=document_label)],
                preview_source="placeholder",
                preview_detail=failure_reason,
            )
        if not shutil.which("pdftoppm"):
            reason = "pdftoppm not found and no Python PDF renderer (PyMuPDF/pypdfium2) available"
        else:
            reason = "pdftoppm failed to render page 1"
        if log_status:
            print(f"approval preview: placeholder — {reason}", file=sys.stderr)
        return PreviewBuildResult(
            previews=[_placeholder_preview(digest_hex=digest_hex, document_label=document_label)],
            preview_source="placeholder",
            preview_detail=reason,
        )

    reason = "no PDF path for page-1 render"
    if log_status:
        print(f"approval preview: placeholder — {reason}", file=sys.stderr)
    return PreviewBuildResult(
        previews=[_placeholder_preview(digest_hex=digest_hex, document_label=document_label)],
        preview_source="placeholder",
        preview_detail=reason,
    )


def _placeholder_preview(*, digest_hex: str, document_label: str | None) -> dict[str, str]:
    shade = 190
    if digest_hex:
        try:
            shade = 180 + (int(digest_hex[:4], 16) % 40)
        except ValueError:
            pass
    elif document_label:
        shade = 180 + (sum(ord(c) for c in document_label[:8]) % 40)
    placeholder = grayscale_png_bytes(width=120, height=150, shade=shade)
    return _encode_preview_bytes(placeholder, content_type="image/png")


def preview_base64_for_prepare(
    *,
    pdf: Path | None,
    digest_hex: str,
    document_label: str | None = None,
) -> str:
    items = build_sign_hash_previews(pdf=pdf, digest_hex=digest_hex, document_label=document_label)
    return items[0]["content_base64"]