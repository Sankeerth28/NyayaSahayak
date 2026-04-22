import streamlit as st
import requests

st.set_page_config(page_title="Nyaya Sahayak")

# 🔴 Mandatory Banner (Compliance)
st.markdown(
    "<h3 style='color:red;'>AI-GENERATED ASSISTANCE - NOT LEGAL ADVICE</h3>",
    unsafe_allow_html=True
)

query = st.text_input("Ask your legal question:")

if st.button("Submit"):
    res = requests.post(
        "https://your-render-url/ask",
        json={"query": query, "language": "en"}
    )

    st.write(res.json())
    
st.markdown(
    "<div style='background-color:red;color:white;padding:10px;'>"
    "AI-GENERATED ASSISTANCE - NOT LEGAL ADVICE"
    "</div>",
    unsafe_allow_html=True
)