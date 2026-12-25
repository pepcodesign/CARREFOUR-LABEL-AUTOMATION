from datetime import date
import pymupdf as fitz
import streamlit as st
import auth
import theme
from extractor.excel_extractor import read_excel
from labels import tag_pad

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
c1, c2, c3 = st.columns(3)
info = {
    "buyer": c1.text_input("Buyer", "Carrefour"),
    "designer": c2.text_input("Designer", auth.get_display_name()),
    "date": c3.date_input("Date", date.today()).strftime("%d-%m-%Y"),
}

if st.button("Generate Tag Pad", type="primary"):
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

