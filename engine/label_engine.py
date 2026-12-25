"""Shared drawing helpers (PyMuPDF). Fonts are embedded in full (no subsetting)
so the text stays editable in Illustrator."""
import json
from pathlib import Path
import pymupdf as fitz

ROOT = Path(__file__).resolve().parent.parent
TEMPLATES = ROOT / "templates" / "Tag"
BLACK = (0, 0, 0, 1)      # CMYK K100
WHITE = (0, 0, 0, 0)

def load_config(name):
    return json.loads((ROOT / "config" / f"{name}_mapping.json").read_text(encoding="utf-8"))


FONT_FILES = {
    "semi": ROOT / "fonts" / "Barlow-SemiBold.ttf",
    "medium": ROOT / "fonts" / "Barlow-Medium.ttf",
    "myriad": ROOT / "fonts" / "MyriadProRegular.otf",
}
FONTS = {k: fitz.Font(fontfile=str(v)) for k, v in FONT_FILES.items()}


def width(text, font, size, sx=1.0):
    return FONTS[font].text_length(text, fontsize=size) * sx


def text(page, x, y, value, font, size, color=BLACK, sx=1.0, align="left", max_w=None):
    """y = baseline. sx = horizontal scale. max_w shrinks long text horizontally."""
    w = width(value, font, size, sx)
    if max_w and w > max_w:
        sx, w = sx * max_w / w, max_w
    if align == "center":
        x -= w / 2
    elif align == "right":
        x -= w
    point = fitz.Point(x, y)
    page.insert_font(fontname=font, fontfile=str(FONT_FILES[font]))
    page.insert_text(point, value, fontname=font, fontsize=size, color=color,
                     morph=(point, fitz.Matrix(sx, 1)))


def place(page, path, rect):
    with fitz.open(path) as src:
        page.show_pdf_page(rect, src, 0, keep_proportion=False)


def ean13_modules(code):
    check = (10 - sum(int(c) * (3 if i % 2 else 1) for i, c in enumerate(code[:12])) % 10) % 10 \
        if code.isdigit() and len(code) == 13 else None
    if check is None or check != int(code[12]):
        raise ValueError(f"Invalid EAN13 barcode: '{code}'")
    left = ["0001101", "0011001", "0010011", "0111101", "0100011",
            "0110001", "0101111", "0111011", "0110111", "0001011"]
    parity = ["LLLLLL", "LLGLGG", "LLGGLG", "LLGGGL", "LGLLGG",
              "LGGLLG", "LGGGLL", "LGLGLG", "LGLGGL", "LGGLGL"][int(code[0])]
    right = [s.translate(str.maketrans("01", "10")) for s in left]
    bits = "101"
    for d, p in zip(code[1:7], parity):
        bits += left[int(d)] if p == "L" else right[int(d)][::-1]
    bits += "01010" + "".join(right[int(d)] for d in code[7:]) + "101"
    return bits


def draw_ean13(page, code, x, y, w, h):
    bits = ean13_modules(code)
    module, i = w / len(bits), 0
    shape = page.new_shape()
    while i < len(bits):
        j = i
        while j < len(bits) and bits[j] == bits[i]:
            j += 1
        if bits[i] == "1":
            shape.draw_rect(fitz.Rect(x + i * module, y, x + j * module, y + h))
        i = j
    shape.finish(color=None, fill=BLACK, width=0)
    shape.commit()
