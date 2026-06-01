import streamlit as st
import json
import os

st.set_page_config(page_title="Tartil", page_icon="🔍", layout="wide")

st.title("🔍 Tartil - Search the Quran")
st.write("Find all occurrences of words and phrases")

# Load Quran data
@st.cache_data
def load_quran():
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    with open(os.path.join(base_dir, 'data', 'quran.json'), 'r', encoding='utf-8') as f:
        return json.load(f)

quran = load_quran()

# Search
search_term = st.text_input("Search for a word or phrase (Arabic)", placeholder="الله")

if search_term:
    st.subheader(f"Results for: {search_term}")
    
    results = []
    for surah in quran:
        surah_num = surah.get('id', 0)
        surah_name = surah.get('name', '')
        for verse in surah.get('verses', []):
            verse_num = verse.get('id', 0)
            verse_text = verse.get('text', '')
            if search_term in verse_text:
                results.append({
                    'surah': surah_num,
                    'surah_name': surah_name,
                    'verse': verse_num,
                    'text': verse_text
                })
    
    st.write(f"Found **{len(results)}** occurrences")
    
    for result in results:
        with st.expander(f"Surah {result['surah']} ({result['surah_name']}), Verse {result['verse']}"):
            # Highlight search term
            highlighted = result['text'].replace(search_term, f"**{search_term}**")
            st.markdown(f"<div dir='rtl' style='font-size:20px;'>{highlighted}</div>", unsafe_allow_html=True)
