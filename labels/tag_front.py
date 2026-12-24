import pymupdf as fitz
from engine.label_engine import TEMPLATES, text

TEMPLATE_PATH = TEMPLATES / "Front_Side.pdf"
RIGHT_OF_EUROS, BASELINE, CENTS_X = 70.17, 243.56, 70.17   # points


def generate(row):
    doc = fitz.open(TEMPLATE_PATH)
    page = doc[0]
    try:
        value = round(float(row["Price"].replace(",", ".")), 2)
    except ValueError:
        raise ValueError(f"Invalid price: '{row['Price']}'")
    euros, cents = f"{value:.2f}".split(".")
    text(page, RIGHT_OF_EUROS, BASELINE, euros, "semi", 54, align="right", max_w=64)
    if cents != "00":                      # buyer rule: no cents on round price
        text(page, CENTS_X, BASELINE, "," + cents, "semi", 17)
    return doc
