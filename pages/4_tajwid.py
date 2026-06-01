import streamlit as st
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database import db

st.set_page_config(page_title="Tajwid", page_icon="🔢", layout="wide")

st.title("🔢 Tajwid - Numerical Analysis")
st.write("Calculate numerical values of Arabic letters (Abjad)")

# Get Tajwid mapping
mapping_doc = db.get_tajwid_mapping()
mapping = mapping_doc.get('mappings', {})

# Display mapping
with st.expander("View Letter-Number Mapping"):
    cols = st.columns(5)
    for idx, (letter, value) in enumerate(mapping.items()):
        with cols[idx % 5]:
            st.write(f"{letter} = {value}")

# Calculate
text = st.text_area("Enter Arabic text", placeholder="بسم الله الرحمن الرحيم")

if text:
    total = 0
    breakdown = []
    
    for char in text:
        if char in mapping:
            value = mapping[char]
            total += value
            breakdown.append(f"{char} ({value})")
    
    st.subheader(f"Total Value: {total}")
    
    if breakdown:
        st.write("Breakdown: " + " + ".join(breakdown))
    
    st.info(f"This is based on the Abjad numeral system used in Arabic gematria")
