import pymupdf as fitz
from engine.label_engine import TEMPLATES, WHITE, text, width, place, draw_ean13, load_config

ALL_SIZES = ["XS", "S", "M", "L", "XL", "XXL", "3XL", "4XL", "5XL"]
BLOCKS = {1: ("Block_1.pdf", 14.17), 2: ("Block_2.pdf", 15.59), 3: ("Block_3.pdf", 21.26)}


def _size_row(page, cfg, sizes, selected, baseline, gap, max_w=100):
    if not sizes:
        return
    c = cfg["size_row"]
    sx, small, big = c["scale_x"], c["font_size"], c["selected_size"]
    widths = [BLOCKS[len(s)][1] if s == selected else width(s, "semi", small, sx) for s in sizes]
    gaps = [2.4 if selected in (a, b) else gap for a, b in zip(sizes, sizes[1:])]
    gaps = [min(g, (max_w - sum(widths)) / len(gaps)) for g in gaps]
    x = cfg["center_x"] - (sum(widths) + sum(gaps)) / 2
    for i, (size, w) in enumerate(zip(sizes, widths)):
        if size == selected:
            top = baseline - 9.75
            place(page, TEMPLATES / "blocks" / BLOCKS[len(size)][0], fitz.Rect(x, top, x + w, top + 15.27))
            text(page, x + w / 2, baseline + 1.35, size, "semi", big, WHITE, sx, "center")
        else:
            text(page, x, baseline, size, "semi", small, sx=sx)
        x += w + (gaps[i] if i < len(gaps) else 0)


def generate(row, sizes):
    """sizes = sizes available for this PO + Style + Color."""
    cfg = load_config("tag_back")
    two_lines = bool({"4XL", "5XL"} & set(sizes))
    doc = fitz.open(TEMPLATES / ("Back_Side2.pdf" if two_lines else "Back_Side1.pdf"))
    page = doc[0]
    selected = row["Size"].upper()
    rows, center = cfg["size_row"], cfg["center_x"]
    if two_lines:
        _size_row(page, cfg, [s for s in sizes if s in ALL_SIZES[:6]], selected, rows["row1_y"], rows["gap_two_line"])
        _size_row(page, cfg, [s for s in sizes if s in ALL_SIZES[6:]], selected, rows["row2_y"], rows["gap_two_line"])
    else:
        _size_row(page, cfg, sizes, selected, rows["row1_y"], rows["gap_one_line"])

    dy = cfg["two_line_shift"] if two_lines else 0
    c = cfg["implantation"]
    text(page, c["x"], c["y"] + dy, row["Implantation"], "medium", c["size"])
    c = cfg["barcode"]
    draw_ean13(page, row["Barcode"], c["x"], c["y"] + dy, c["width"], c["height"])
    c = cfg["barcode_number"]
    text(page, center, c["y"] + dy, row["Barcode"], "medium", c["size"], align="center")

    c = cfg["reference"]
    ref, rest = row["Style"], f" - {row['Color']} - {row['Season']}"
    w1 = width(ref, "medium", c["style_size"])
    w2 = width(rest, "medium", c["other_size"])
    scale = min(1.0, c["max_width"] / (w1 + w2))
    x = center - (w1 + w2) * scale / 2
    text(page, x, c["y"] + dy, ref, "medium", c["style_size"], sx=scale)
    text(page, x + w1 * scale, c["y"] + dy, rest, "medium", c["other_size"], sx=scale)

    c = cfg["designation"]
    for y, key in ((c["y1"], "Polish"), (c["y2"], "Romanian")):
        text(page, center, y + dy, row[key], "myriad", c["size"], align="center", max_w=c["max_width"])

    logo = TEMPLATES / "oeko_tex" / "logo.pdf"      # optional, added later
    if logo.exists():
        with fitz.open(logo) as src:
            page.show_pdf_page(fitz.Rect(cfg["oeko_tex"]["rect"]), src, 0)
    return doc
