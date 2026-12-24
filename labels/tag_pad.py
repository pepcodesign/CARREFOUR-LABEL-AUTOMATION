import pymupdf as fitz
from engine.label_engine import TEMPLATES, text
from labels import tag_front, tag_back

TEMPLATE_PATH = TEMPLATES / "Pad.pdf"
W, H = 108.217, 252.783
FRONT_X = 66.22
BACK_X = [179.60, 293.11, 406.54, 519.92, 633.39]
ROW_Y = [230.96, 489.12]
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
        head = [info["buyer"], first["Supplier"], "38 x 89 mm", first["Department"], first["Country"]]
        for i, value in enumerate(head):
            text(page, 544.2, 35.5 + i * 14.07, value, "medium", 8, max_w=170)
        for i, key in enumerate(GROUP):
            text(page, 105.3, 143.4 + i * 14.0, first[key], "medium", 8)
        text(page, 784.1, 136.7, info["date"], "medium", 8)
        text(page, 784.1, 150.7, info["designer"], "medium", 8, max_w=55)
        text(page, 826, 755, f"{number} of {len(groups)} Page", "medium", 8, align="right")

        _show(page, tag_front.generate(first), FRONT_X, ROW_Y[0])
        for i, row in enumerate(rows):
            r, c = divmod(i, len(BACK_X))
            _show(page, tag_back.generate(row, sizes), BACK_X[c], ROW_Y[r])
    return out
