import pymupdf as fitz
from engine.label_engine import TEMPLATES, text, load_config

TEMPLATE_PATH = TEMPLATES / "Front_Side.pdf"


def generate(row):
    doc = fitz.open(TEMPLATE_PATH)
    page = doc[0]
    c = load_config("tag_front")["price"]
    try:
        value = round(float(row["Price"].replace(",", ".")), 2)
    except ValueError:
        raise ValueError(f"Invalid price: '{row['Price']}'")
    euros, cents = f"{value:.2f}".split(".")
    text(page, c["right_x"], c["baseline"], euros, "semi", c["euro_size"], align="right", max_w=c["max_width"])
    if cents != "00":                      # buyer rule: no cents on round price
        text(page, c["right_x"], c["baseline"], "," + cents, "semi", c["cent_size"])
    return doc
