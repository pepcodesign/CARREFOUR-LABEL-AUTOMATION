import pymupdf as fitz
from engine.label_engine import TEMPLATES, WHITE, text, width, place, draw_ean13

ALL_SIZES = ["XS", "S", "M", "L", "XL", "XXL", "3XL", "4XL", "5XL"]
CENTER = 54.11
BLOCKS = {1: ("Block_1.pdf", 14.17), 2: ("Block_2.pdf", 15.59), 3: ("Block_3.pdf", 21.26)}
SX = 0.95   # buyer spec: size text condensed 95%


def _size_row(page, sizes, selected, baseline, gap, max_w=100):
    if not sizes:
        return
    widths = [BLOCKS[len(s)][1] if s == selected else width(s, "semi", 7, SX) for s in sizes]
    gaps = [2.4 if selected in (a, b) else gap for a, b in zip(sizes, sizes[1:])]
    gaps = [min(g, (max_w - sum(widths)) / len(gaps)) for g in gaps]
    x = CENTER - (sum(widths) + sum(gaps)) / 2
    for i, (size, w) in enumerate(zip(sizes, widths)):
        if size == selected:
            top = baseline - 9.75
            place(page, TEMPLATES / "blocks" / BLOCKS[len(size)][0], fitz.Rect(x, top, x + w, top + 15.27))
            text(page, x + w / 2, baseline + 1.35, size, "semi", 10, WHITE, SX, "center")
        else:
            text(page, x, baseline, size, "semi", 7, sx=SX)
        x += w + (gaps[i] if i < len(gaps) else 0)


def generate(row, sizes):
    """sizes = sizes available for this PO + Style + Color."""
    two_lines = bool({"4XL", "5XL"} & set(sizes))
    doc = fitz.open(TEMPLATES / ("Back_Side2.pdf" if two_lines else "Back_Side1.pdf"))
    page = doc[0]
    selected = row["Size"].upper()
    if two_lines:
        _size_row(page, [s for s in sizes if s in ALL_SIZES[:6]], selected, 42.18, 6)
        _size_row(page, [s for s in sizes if s in ALL_SIZES[6:]], selected, 57.44, 6)
    else:
        _size_row(page, sizes, selected, 42.18, 4.2)

    dy = 13.95 if two_lines else 0
    text(page, 16.55, 71.78 + dy, row["Implantation"], "medium", 5)
    draw_ean13(page, row["Barcode"], 16.55, 74.26 + dy, 75.12, 17.01)
    text(page, CENTER, 96.27 + dy, row["Barcode"], "medium", 5, align="center")

    ref, rest = row["Style"], f" - {row['Color']} - {row['Season']}"
    w1, w2 = width(ref, "medium", 7), width(rest, "medium", 5)
    scale = min(1.0, 98 / (w1 + w2))
    x = CENTER - (w1 + w2) * scale / 2
    text(page, x, 102.08 + dy, ref, "medium", 7, sx=scale)
    text(page, x + w1 * scale, 102.08 + dy, rest, "medium", 5, sx=scale)

    for y, key in ((110.01, "Polish"), (116.01, "Romanian")):
        text(page, CENTER, y + dy, row[key], "myriad", 5, align="center", max_w=96)
    return doc
