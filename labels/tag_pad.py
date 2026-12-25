import pymupdf as fitz
from engine.label_engine import TEMPLATES, text, load_config
from labels import tag_front, tag_back

TEMPLATE_PATH = TEMPLATES / "Pad.pdf"
CFG = load_config("tag_pad")
W, H = CFG["tag_size"]
BACK_X, ROW_Y = CFG["back_x"], CFG["row_y"]
GROUP = ["PO", "Style", "Color"]


def _rect(x, y):
    return fitz.Rect(x, y, x + W, y + H)


def _show(page, doc, x, y):
    page.show_pdf_page(_rect(x, y), doc, 0)
    doc.close()


def generate_batch(df, info):
    """One pad page per PO + Style + Color. info = buyer, date, designer."""
    groups = list(df.groupby(GROUP, sort=False))
    out = fitz.open()
    for number, (_, group) in enumerate(groups, 1):
        rows = group.to_dict("records")
        unknown = [r["Size"] for r in rows if r["Size"].upper() not in tag_back.ALL_SIZES]
        if unknown:
            raise ValueError(f"Unknown size(s): {', '.join(unknown)}")
        rows.sort(key=lambda r: tag_back.ALL_SIZES.index(r["Size"].upper()))
        sizes = list(dict.fromkeys(r["Size"].upper() for r in rows))
        if len(rows) > len(BACK_X) * len(ROW_Y):
            raise ValueError(f"{rows[0]['Style']} {rows[0]['Color']}: more than 10 tags on one pad.")
        if len({r["Price"] for r in rows}) > 1:
            raise ValueError(f"{rows[0]['Style']} {rows[0]['Color']}: more than one price.")

        with fitz.open(TEMPLATE_PATH) as pad:
            out.insert_pdf(pad)
        page = out[-1]
        first = rows[0]
        head = [info["buyer"], first["Supplier"], CFG["measurement"], first["Department"], first["Country"]]
        size, h, o = CFG["font_size"], CFG["header"], CFG["order"]
        for i, value in enumerate(head):
            text(page, h["x"], h["y"] + i * h["line_gap"], value, "medium", size, max_w=170)
        for i, key in enumerate(GROUP):
            text(page, o["x"], o["y"] + i * o["line_gap"], first[key], "medium", size)
        text(page, CFG["date"]["x"], CFG["date"]["y"], info["date"], "medium", size)
        text(page, CFG["designer"]["x"], CFG["designer"]["y"], info["designer"], "medium", size, max_w=55)
        text(page, CFG["page_no"]["right_x"], CFG["page_no"]["y"], f"{number} of {len(groups)} Page",
             "medium", size, align="right")

        _show(page, tag_front.generate(first), *CFG["front"])
        for i, row in enumerate(rows):
            r, c = divmod(i, len(BACK_X))
            _show(page, tag_back.generate(row, sizes), BACK_X[c], ROW_Y[r])
    return out
