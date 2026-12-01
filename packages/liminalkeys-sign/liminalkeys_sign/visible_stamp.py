"""Visible PAdES signature placement and appearance for prepare."""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

from pyhanko.pdf_utils.reader import PdfFileReader
from pyhanko.pdf_utils.rw_common import find_inherited_value_in_tree

from liminalkeys_sign.liminal_stamp import LiminalKeysStampStyle, patch_sig_appearance_setup
from liminalkeys_sign.stamp_layout import STAMP_FOOTER_LEFT
from liminalkeys_sign.stamp_watermark import BRAND_LOGO_SOURCE

patch_sig_appearance_setup()

STAMP_ANCHORS = frozenset({"bottom-right", "bottom-left", "top-right", "top-left"})

DEFAULT_STAMP_WIDTH_PT = 248.0
DEFAULT_STAMP_HEIGHT_PT = 96.0

# Re-export for docs/tests
STAMP_FOOTER_EN = STAMP_FOOTER_LEFT
LK_LOGO_ASSET = BRAND_LOGO_SOURCE


@dataclass(frozen=True)
class VisibleStampOptions:
    page: str = "last"
    anchor: str = "bottom-right"
    margin_pt: float = 36.0
    width_pt: float = DEFAULT_STAMP_WIDTH_PT
    height_pt: float = DEFAULT_STAMP_HEIGHT_PT
    reason: str | None = None
    logo_path: Path | None = None
    locale: str = "en-US"
    timezone: str | None = None


def normalize_anchor(anchor: str) -> str:
    normalized = anchor.strip().lower().replace("_", "-")
    if normalized not in STAMP_ANCHORS:
        allowed = ", ".join(sorted(STAMP_ANCHORS))
        raise ValueError(f"stamp anchor must be one of {allowed}, got {anchor!r}")
    return normalized


def parse_stamp_page(spec: str, page_count: int) -> int:
    token = spec.strip().lower()
    if token == "first":
        return 0
    if token == "last":
        return -1
    if not re.fullmatch(r"[0-9]+", token):
        raise ValueError(f"stamp page must be first, last, or a positive integer, got {spec!r}")
    page_num = int(token)
    if page_num < 1 or page_num > page_count:
        raise ValueError(f"stamp page {page_num} out of range (document has {page_count} page(s))")
    return page_num - 1


def _page_ref(reader: PdfFileReader, page_index: int):
    if page_index < 0:
        page_index = int(reader.root["/Pages"]["/Count"]) + page_index
    kids = reader.root["/Pages"]["/Kids"]
    if page_index < 0 or page_index >= len(kids):
        raise ValueError(f"page index {page_index} out of range")
    return kids[page_index].get_object()


def _box_tuple(page_obj, key: str) -> tuple[float, float, float, float] | None:
    try:
        raw = find_inherited_value_in_tree(page_obj, key, "/Parent")
    except (KeyError, TypeError):
        return None
    if raw is None:
        return None
    return tuple(float(x) for x in raw)


def _intersect_boxes(
    a: tuple[float, float, float, float],
    b: tuple[float, float, float, float],
) -> tuple[float, float, float, float]:
    x0 = max(a[0], b[0])
    y0 = max(a[1], b[1])
    x1 = min(a[2], b[2])
    y1 = min(a[3], b[3])
    if x1 <= x0 or y1 <= y0:
        return a
    return (x0, y0, x1, y1)


def page_placement_context(
    reader: PdfFileReader,
    page_index: int,
) -> tuple[tuple[float, float, float, float], int]:
    """CropBox ∩ MediaBox (PDF default) and clockwise /Rotate in degrees."""
    page_obj = _page_ref(reader, page_index)
    media = _box_tuple(page_obj, "/MediaBox")
    if media is None:
        raise ValueError("page missing MediaBox")
    crop = _box_tuple(page_obj, "/CropBox")
    if crop is not None:
        bounds = _intersect_boxes(media, crop)
    else:
        bounds = media
    rotate_raw = find_inherited_value_in_tree(page_obj, "/Rotate", "/Parent")
    rotate = 0 if rotate_raw is None else int(rotate_raw) % 360
    return bounds, rotate


def _media_box_for_page(reader: PdfFileReader, page_index: int) -> tuple[float, float, float, float]:
    page_obj = _page_ref(reader, page_index)
    mb = find_inherited_value_in_tree(page_obj, "/MediaBox", "/Parent")
    return tuple(float(x) for x in mb)


_ANCHOR_ROTATE_MAP: dict[int, dict[str, str]] = {
    0: {a: a for a in STAMP_ANCHORS},
    90: {
        "bottom-right": "top-right",
        "bottom-left": "top-left",
        "top-right": "bottom-right",
        "top-left": "bottom-left",
    },
    180: {
        "bottom-right": "top-left",
        "bottom-left": "top-right",
        "top-right": "bottom-left",
        "top-left": "bottom-right",
    },
    270: {
        "bottom-right": "bottom-left",
        "bottom-left": "bottom-right",
        "top-right": "top-left",
        "top-left": "top-right",
    },
}


def anchor_in_user_space(anchor: str, rotate_deg: int) -> str:
    mapping = _ANCHOR_ROTATE_MAP.get(rotate_deg % 360, _ANCHOR_ROTATE_MAP[0])
    return mapping[normalize_anchor(anchor)]


def clamp_visible_box(
    box: tuple[float, float, float, float],
    page_box: tuple[float, float, float, float],
    margin_pt: float,
) -> tuple[int, int, int, int]:
    """Keep the full widget rectangle inside page_box with margin (never draw out of bounds)."""
    x0, y0, x1, y1 = page_box
    ll_x, ll_y, ur_x, ur_y = box
    min_x = x0 + margin_pt
    min_y = y0 + margin_pt
    max_x = x1 - margin_pt
    max_y = y1 - margin_pt
    w = max(1.0, ur_x - ll_x)
    h = max(1.0, ur_y - ll_y)
    avail_w = max(1.0, max_x - min_x)
    avail_h = max(1.0, max_y - min_y)
    w = min(w, avail_w)
    h = min(h, avail_h)
    ll_x = max(min_x, min(ll_x, max_x - w))
    ll_y = max(min_y, min(ll_y, max_y - h))
    ur_x = ll_x + w
    ur_y = ll_y + h
    return int(ll_x), int(ll_y), int(ur_x), int(ur_y)


def pdf_page_count(reader: PdfFileReader) -> int:
    return int(reader.root["/Pages"]["/Count"])


def compute_visible_box(
    page_box: tuple[float, float, float, float],
    anchor: str,
    margin_pt: float,
    width_pt: float,
    height_pt: float,
    *,
    rotate_deg: int = 0,
) -> tuple[int, int, int, int]:
    x0, y0, x1, y1 = page_box
    page_w = x1 - x0
    page_h = y1 - y0
    max_w = max(1.0, page_w - 2 * margin_pt)
    max_h = max(1.0, page_h - 2 * margin_pt)
    stamp_w = min(float(width_pt), max_w)
    stamp_h = min(float(height_pt), max_h)
    anchor_norm = anchor_in_user_space(anchor, rotate_deg)
    if anchor_norm == "bottom-right":
        ll_x = x0 + page_w - margin_pt - stamp_w
        ll_y = y0 + margin_pt
    elif anchor_norm == "bottom-left":
        ll_x = x0 + margin_pt
        ll_y = y0 + margin_pt
    elif anchor_norm == "top-right":
        ll_x = x0 + page_w - margin_pt - stamp_w
        ll_y = y0 + page_h - margin_pt - stamp_h
    else:  # top-left
        ll_x = x0 + margin_pt
        ll_y = y0 + page_h - margin_pt - stamp_h
    ur_x = ll_x + stamp_w
    ur_y = ll_y + stamp_h
    return clamp_visible_box((ll_x, ll_y, ur_x, ur_y), page_box, margin_pt)


def build_text_stamp_style(options: VisibleStampOptions) -> LiminalKeysStampStyle:
    return LiminalKeysStampStyle(
        locale=options.locale,
        timezone=options.timezone,
        reason=options.reason,
        logo_path=options.logo_path,
    )


def resolve_field_placement(
    input_pdf: Path,
    options: VisibleStampOptions,
) -> tuple[int, tuple[int, int, int, int]]:
    with input_pdf.open("rb") as inf:
        reader = PdfFileReader(inf)
        count = pdf_page_count(reader)
        on_page = parse_stamp_page(options.page, count)
        page_idx = on_page if on_page >= 0 else count - 1
        placement_box, rotate = page_placement_context(reader, page_idx)
    box = compute_visible_box(
        placement_box,
        options.anchor,
        options.margin_pt,
        options.width_pt,
        options.height_pt,
        rotate_deg=rotate,
    )
    return on_page, box


def _cert_issuer_cn(cert: object) -> str:
    try:
        native = cert.issuer.native  # type: ignore[attr-defined]
    except AttributeError:
        return "Unknown"
    if isinstance(native, dict):
        for key in ("common_name", "organization_name"):
            if key in native:
                val = native[key]
                return str(val[0] if isinstance(val, list) else val)
    try:
        return cert.issuer.human_friendly  # type: ignore[attr-defined]
    except AttributeError:
        return "Unknown"


def stamp_appearance_text_params(cert: object, stamp: VisibleStampOptions) -> dict[str, str]:
    params = {
        "cert_issuer": _cert_issuer_cn(cert),
        "cert_serial": format(cert.serial_number, "X"),  # type: ignore[attr-defined]
    }
    if stamp.reason:
        params["reason"] = stamp.reason
    return params
