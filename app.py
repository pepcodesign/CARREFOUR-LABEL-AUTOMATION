from datetime import datetime, timedelta, timezone
import pymupdf as fitz
import streamlit as st
import auth
import theme
from extractor.excel_extractor import read_excel
from labels import tag_pad

BD_TIME = timezone(timedelta(hours=6))  # server runs on UTC

st.set_page_config(page_title="Carrefour Label Automation", layout="wide")
theme.load_css()
if not auth.check_login():
    st.stop()
auth.logout_button()
theme.main_header("Carrefour Label Automation")

file = st.file_uploader("Upload order Excel", type=["xlsx"])
if not file:
    st.stop()
try:
    data = read_excel(file)
except ValueError as e:
    st.error(str(e))
    st.stop()

data = st.data_editor(data, use_container_width=True, key=f"edit_{file.file_id}").fillna("")
info = {
    "buyer": "Carrefour",
    "designer": auth.get_display_name(),
    "date": datetime.now(BD_TIME).strftime("%d-%m-%Y"),
}

left, right = st.columns(2)
layout_clicked = left.button("Layout Generate", type="primary", use_container_width=True)
plate_clicked = right.button("Plate Generate", use_container_width=True)

if plate_clicked:
    st.info("Plate Generate is coming soon.")

if layout_clicked:
    try:
        with tag_pad.generate_batch(data, info) as doc:
            pdf = doc.tobytes(garbage=4, deflate=True)
    except ValueError as e:
        st.error(str(e))
        st.stop()
    po = data["PO"].iloc[0]
    with fitz.open(stream=pdf, filetype="pdf") as doc:
        st.success(f"{doc.page_count} pad page(s) ready.")
        st.download_button("Download PDF", pdf, f"Carrefour_{po}_Tag_Pad.pdf", "application/pdf")
        st.image(doc[0].get_pixmap(dpi=130).tobytes("png"), caption="Page 1 preview")
