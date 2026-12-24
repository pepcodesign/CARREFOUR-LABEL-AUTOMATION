"""Read the Carrefour order Excel into a clean DataFrame."""
import pandas as pd

COLUMNS = {
    "po number": "PO", "supplier name": "Supplier", "country name": "Country",
    "department": "Department", "season code": "Season", "price": "Price",
    "implantation": "Implantation", "polsih translation": "Polish",
    "polish translation": "Polish", "romanian translation": "Romanian",
    "style": "Style", "color": "Color", "size": "Size", "unit barcode": "Barcode",
}


def _clean(value):
    return "" if pd.isna(value) else str(value).strip()


def read_excel(file):
    raw = pd.read_excel(file, header=None, dtype=str)
    header = next((i for i, r in raw.iterrows()
                   if "po number" in [_clean(v).lower() for v in r]), None)
    if header is None:
        raise ValueError("Header row with 'Po Number' not found.")
    names = [_clean(v).lower() for v in raw.iloc[header]]
    cols = {i: COLUMNS[n] for i, n in enumerate(names) if n in COLUMNS}
    missing = sorted(set(COLUMNS.values()) - set(cols.values()))
    if missing:
        raise ValueError("Missing column(s): " + ", ".join(missing))
    df = raw.iloc[header + 1:, list(cols)].copy()
    df.columns = list(cols.values())
    df = df.apply(lambda s: s.map(_clean))
    return df[(df["Style"] != "") | (df["Barcode"] != "")].reset_index(drop=True)
