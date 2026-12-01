"""Visible stamp placement inside page boxes (A4, Letter, crop)."""

from __future__ import annotations

from pathlib import Path

import pytest
from pyhanko.pdf_utils import generic, writer

from liminalkeys_sign.visible_stamp import (
    VisibleStampOptions,
    compute_visible_box,
    resolve_field_placement,
)

ANTONIO_CN = "VILA JUAREZ ANTONIO - 02631144J"


def _blank_pdf(path: Path, media_box: list[float], *, crop_box: list[float] | None = None, rotate: int = 0) -> None:
    w = writer.PdfFileWriter()
    stream = generic.StreamObject(stream_data=b"BT /F1 12 Tf 72 720 Td (page) Tj ET")
    font = generic.DictionaryObject(
        {
            generic.NameObject("/Type"): generic.NameObject("/Font"),
            generic.NameObject("/Subtype"): generic.NameObject("/Type1"),
            generic.NameObject("/BaseFont"): generic.NameObject("/Helvetica"),
        }
    )
    resources = generic.DictionaryObject(
        {generic.NameObject("/Font"): generic.DictionaryObject({generic.NameObject("/F1"): w.add_object(font)})}
    )
    page_dict: dict = {
        "contents": w.add_object(stream),
        "media_box": media_box,
        "resources": resources,
    }
    if crop_box is not None:
        page_dict["crop_box"] = crop_box
    if rotate:
        page_dict["rotate"] = rotate
    page = writer.PageObject(**page_dict)
    w.insert_page(page)
    with path.open("wb") as outf:
        w.write(outf)


@pytest.mark.parametrize(
    "media_box",
    [
        (0.0, 0.0, 612.0, 792.0),  # US Letter
        (0.0, 0.0, 595.28, 841.89),  # A4
    ],
)
def test_compute_visible_box_stays_inside_page(media_box):
    margin = 36.0
    box = compute_visible_box(media_box, "bottom-right", margin, 248.0, 96.0)
    x0, y0, x1, y1 = media_box
    assert box[0] >= int(x0 + margin)
    assert box[1] >= int(y0 + margin)
    assert box[2] <= int(x1 - margin + 0.5)
    assert box[3] <= int(y1 - margin + 0.5)


def test_compute_visible_box_respects_tight_crop_box():
    media = (0.0, 0.0, 612.0, 792.0)
    crop = (0.0, 0.0, 520.0, 792.0)  # narrower than stamp anchor math on full media
    effective = (max(media[0], crop[0]), max(media[1], crop[1]), min(media[2], crop[2]), min(media[3], crop[3]))
    box = compute_visible_box(effective, "bottom-right", 36.0, 248.0, 96.0)
    assert box[2] <= int(crop[2] - 36)


def test_resolve_field_placement_on_a4_pdf(tmp_path: Path):
    pdf = tmp_path / "a4.pdf"
    _blank_pdf(pdf, [0, 0, 595.28, 841.89])
    _page, box = resolve_field_placement(pdf, VisibleStampOptions(page="first"))
    assert box[2] <= 595


def test_long_cn_fits_stamp_column():
    from liminalkeys_sign.stamp_layout import fit_value_in_column, text_width, value_column_max_width

    w, h = 248.0, 96.0
    max_w = value_column_max_width(w, h / 60.0)
    fitted = fit_value_in_column(ANTONIO_CN, "Helvetica-Bold", 10.4, max_w, max_lines=2)
    lines = fitted.lines or (fitted.text,)
    for line in lines:
        assert text_width(line, "Helvetica-Bold", fitted.size_pt) <= max_w + 0.25
    assert "VILA" in lines[0] or ANTONIO_CN.startswith(fitted.text[:4])


def test_prepare_stamp_widget_inside_page_a4(signing_material, tmp_path: Path, work_dir: Path):
    pytest.importorskip("fitz")
    import fitz
    import pickle

    pdf = tmp_path / "a4-long-cn.pdf"
    _blank_pdf(pdf, [0, 0, 595.28, 841.89])
    from liminalkeys_sign.prepare import run_prepare

    prep = run_prepare(
        pdf,
        signing_material["leaf_path"],
        work_dir,
        visible_signature=True,
        stamp_options=VisibleStampOptions(page="first", reason="Antonio A4 retest"),
    )
    assert len(prep.digest_hex) == 64
    state = pickle.loads((work_dir / "state.pkl").read_bytes())
    prepared = work_dir / "prepared-visible.pdf"
    prepared.write_bytes(state["pdf"])
    doc = fitz.open(prepared)
    try:
        page = doc[0]
        rect = None
        for widget in page.widgets() or []:
            if widget.field_name == "LiminalAgentSig":
                rect = widget.rect
                break
        assert rect is not None
        page_rect = page.rect
        assert rect.x1 <= page_rect.x1 + 0.5
        assert rect.x0 >= -0.5
    finally:
        doc.close()