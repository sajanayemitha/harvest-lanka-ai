"""Streamlit UI. Run (with backend running): streamlit run frontend/app.py"""
import requests, streamlit as st

st.title("Harvest Lanka AI")
st.caption("Paddy farming assistant for Polonnaruwa - project under development. "
           "Always confirm pest, disease and chemical advice with an agricultural officer.")
q = st.text_input("Ask a question")
if st.button("Ask") and q:
    r = requests.post("http://localhost:8000/ask", json={"question": q}, timeout=120)
    data = r.json()
    st.write(data["answer"])
    with st.expander("Sources"):
        for s in data["sources"]:
            st.write(f"{s['source']} - page {s['page']}")
