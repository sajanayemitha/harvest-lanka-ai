"""Streamlit UI. Run (with backend running): streamlit run frontend/app.py"""
import requests, streamlit as st

st.title("Harvest Lanka AI")
st.caption("Paddy farming assistant for Polonnaruwa - project under development. "
           "Always confirm pest, disease and chemical advice with an agricultural officer.")

q = st.text_input("Ask a question")
category = st.selectbox("Category (optional)",
                        ["All", "fertiliser", "pest", "disease", "varieties", "cultivation", "weather"])

if st.button("Ask") and q:
    try:
        # "All" means no filter, so send None instead
        payload = {"question": q, "category": None if category == "All" else category}
        r = requests.post("http://localhost:8000/ask", json=payload, timeout=300)
        data = r.json()
        st.write(data["answer"])
        if data["sources"]:                  # a refusal has no sources
            st.subheader("Sources")
            for s in data["sources"]:
                st.write(f"{s['source']} - page {s['page']}")
    except Exception:
        st.error("Something went wrong. Please try again.")