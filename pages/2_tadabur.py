import streamlit as st
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database import db

st.set_page_config(page_title="Tadabur", page_icon="📖", layout="wide")

st.title("📖 Tadabur - Word Definitions")
st.write("Explore word-by-word definitions in multiple languages")

# Search for word
word = st.text_input("Enter an Arabic word", placeholder="الله")

if word:
    st.subheader(f"Definitions for: {word}")
    
    # Language filter
    lang = st.selectbox("Filter by language", ["All", "ar", "en", "fr"])
    lang_filter = None if lang == "All" else lang
    
    definitions = db.get_definitions(word, language=lang_filter)
    
    if definitions:
        for defn in definitions:
            st.info(f"**{defn['language'].upper()}**: {defn['definition']}")
            st.caption(f"By: {defn['user_id']}")
    else:
        st.warning("No definitions found")
    
    # Add definition
    st.markdown("---")
    st.subheader("Contribute a Definition")
    
    if 'user' in st.session_state and st.session_state.user:
        new_lang = st.selectbox("Language", ["ar", "en", "fr", "es", "de"])
        new_def = st.text_area("Definition")
        
        if st.button("Submit Definition"):
            if new_def:
                db.add_definition(word, new_lang, new_def, st.session_state.user)
                st.success("Definition submitted for admin approval!")
    else:
        st.warning("Please login to contribute definitions")
