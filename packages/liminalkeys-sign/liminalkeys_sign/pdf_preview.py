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


@dataclass(frozen=True)
class PreviewBuildResult:
    previews: list[dict[str, str]]
    preview_source: str
    preview_detail: str


def _encode_preview_bytes(data: bytes, *, content_type: str) -> dict[str, str]:
    return {
        "content_type": content_type,
        "content_base64": base64.standard_b64encode(data).decode("ascii"),
    }


def _pdftoppm_run(
    pdf: Path,
    *,
    image_format: str,
    dpi: int,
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
            "-r",
            str(dpi),
            "-f",
            "1",
            "-l",
            "1",
        ]
        if image_format == "jpeg" and jpeg_quality is not None:
            cmd.extend(["-jpegopt", f"quality={jpeg_quality}"])
        cmd.extend([str(pdf), str(prefix)])
        proc = subprocess.run(cmd, capture_output=True, check=False)
        if proc.returncode != 0:
            return None
        ext = ".png" if image_format == "png" else ".jpg"
        out_path = prefix.with_suffix(ext)
        if not out_path.is_file():
            return None
        return out_path.read_bytes()


def _pdftoppm_png(pdf: Path, *, dpi: int = RENDER_DPI) -> bytes | None:
    return _pdftoppm_run(pdf, image_format="png", dpi=dpi)


def _pdftoppm_jpeg(pdf: Path, *, dpi: int, quality: int) -> bytes | None:
    return _pdftoppm_run(pdf, image_format="jpeg", dpi=dpi, jpeg_quality=quality)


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


def _fit_preview_under_limit(body: bytes, content_type: str, *, raw_png: bytes | None) -> tuple[bytes, str]:
    target = TARGET_PREVIEW_BYTES if _pillow_available() else TARGET_PREVIEW_BYTES_NO_PILLOW
    if len(body) <= MAX_SIGN_HASH_PREVIEW_BYTES and len(body) <= target:
        return body, content_type
    if raw_png is None:
        if len(body) > MAX_SIGN_HASH_PREVIEW_BYTES:
            return body[:MAX_SIGN_HASH_PREVIEW_BYTES], content_type
        return body, content_type

    for edge, webp_q, jpeg_q in (
        (FALLBACK_MAX_EDGE, FALLBACK_WEBP_QUALITY, 72),
        (480, 52, 65),
        (360, 42, 55),
        (240, 35, 48),
    ):
        body, content_type = _shrink_image(
            raw_png, max_edge=edge, webp_quality=webp_q, jpeg_quality=jpeg_q
        )
        if len(body) <= MAX_SIGN_HASH_PREVIEW_BYTES:
            return body, content_type

    return body, content_type


def _jpeg_without_pillow(pdf: Path) -> tuple[bytes, str] | None:
    best: tuple[bytes, str] | None = None
    for dpi in (RENDER_DPI, 96, 80, 72, 56, 48):
        for quality in (75, 68, 60, 52, 45):
            jpeg = _pdftoppm_jpeg(pdf, dpi=dpi, quality=quality)
            if not jpeg:
                continue
            candidate = (jpeg, "image/jpeg")
            if len(jpeg) <= TARGET_PREVIEW_BYTES_NO_PILLOW:
                return candidate
            if best is None or len(jpeg) < len(best[0]):
                best = candidate
    if best is not None:
        return best

    for scale, quality in ((1.5, 75), (1.25, 70), (1.0, 65), (0.85, 58)):
        for render in (_render_with_pymupdf, _render_with_pypdfium2):
            jpeg = render(pdf, scale=scale, jpeg_quality=quality)
            if not jpeg:
                continue
            candidate = (jpeg, "image/jpeg")
            if len(jpeg) <= TARGET_PREVIEW_BYTES_NO_PILLOW:
                return candidate
            if best is None or len(jpeg) < len(best[0]):
                best = candidate
    return best


def _render_page1(pdf: Path) -> PreviewBuildResult | None:
    if _pillow_available():
        raw_png = _pdftoppm_png(pdf)
        if raw_png:
            body, content_type = _shrink_image(raw_png)
            body, content_type = _fit_preview_under_limit(body, content_type, raw_png=raw_png)
            detail = f"page 1 via pdftoppm + Pillow ({content_type}, {len(body)} bytes)"
            return PreviewBuildResult(
                previews=[_encode_preview_bytes(body, content_type=content_type)],
                preview_source="page_render",
                preview_detail=detail,
            )
        for scale, quality in ((RENDER_DPI / 72, 78), (96 / 72, 72), (72 / 72, 68)):
            for name, render in (("PyMuPDF", _render_with_pymupdf), ("pypdfium2", _render_with_pypdfium2)):
                jpeg = render(pdf, scale=scale, jpeg_quality=quality)
                if not jpeg:
                    continue
                body, content_type = _shrink_image(jpeg)
                body, content_type = _fit_preview_under_limit(body, content_type, raw_png=jpeg)
                detail = f"page 1 via {name} + Pillow ({content_type}, {len(body)} bytes)"
                return PreviewBuildResult(
                    previews=[_encode_preview_bytes(body, content_type=content_type)],
                    preview_source="page_render",
                    preview_detail=detail,
                )

    jpeg_result = _jpeg_without_pillow(pdf)
    if jpeg_result:
        body, content_type = jpeg_result
        if len(body) > MAX_SIGN_HASH_PREVIEW_BYTES:
            body = body[:MAX_SIGN_HASH_PREVIEW_BYTES]
        if shutil.which("pdftoppm"):
            detail = f"page 1 via pdftoppm JPEG ({content_type}, {len(body)} bytes)"
        else:
            detail = f"page 1 via Python PDF renderer ({content_type}, {len(body)} bytes)"
        return PreviewBuildResult(
            previews=[_encode_preview_bytes(body, content_type=content_type)],
            preview_source="page_render",
            preview_detail=detail,
        )

    raw_png = _pdftoppm_png(pdf)
    if raw_png:
        body, content_type = raw_png, "image/png"
        if len(body) > MAX_SIGN_HASH_PREVIEW_BYTES:
            body = body[:MAX_SIGN_HASH_PREVIEW_BYTES]
        detail = (
            f"page 1 via pdftoppm PNG without Pillow ({len(body)} bytes; "
            "install Pillow for smaller WebP/JPEG)"
        )
        return PreviewBuildResult(
            previews=[_encode_preview_bytes(body, content_type=content_type)],
            preview_source="page_render",
            preview_detail=detail,
        )
    return None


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
        rendered = _render_page1(pdf)
        if rendered is not None:
            if log_status:
                print(
                    f"approval preview: {rendered.preview_source} — {rendered.preview_detail}",
                    file=sys.stderr,
                )
            return rendered
        if not shutil.which("pdftoppm"):
            reason = "pdftoppm not found and no Python PDF renderer (PyMuPDF/pypdfium2) available"
        else:
            reason = "pdftoppm failed to render page 1"
        if log_status:
            print(f"approval preview: placeholder — {reason}", file=sys.stderr)
        placeholder = _placeholder_preview(digest_hex=digest_hex, document_label=document_label)
        return PreviewBuildResult(
            previews=[placeholder],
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