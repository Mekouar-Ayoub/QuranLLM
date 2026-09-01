import streamlit as st
import json
import os
import re

st.set_page_config(page_title="Tartil", page_icon="🔍", layout="wide")

st.title("🔍 Tartil - Search the Quran")
st.write("Find all occurrences of words and phrases")

# Arabic diacritics only (explicit ranges, consonants are preserved)
_DIACRITICS = re.compile(
    '[ؐ-ؚ'
    'ً-ٟ'
    'ٰ'
    'ۖ-ۜ'
    '۟-ۤ'
    'ۧۨ'
    '۪-ۭ]'
)


def strip_diacritics(text: str) -> str:
    return _DIACRITICS.sub('', text)


@st.cache_data
def load_quran():
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    with open(os.path.join(base_dir, 'data', 'quran.json'), 'r', encoding='utf-8') as f:
        return json.load(f)


@st.cache_data
def load_translations_en():
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    path = os.path.join(base_dir, "data", "quran_en.json")
    if not os.path.exists(path):
        return {}
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    lookup = {}
    for surah in data:
        for verse in surah.get("verses", []):
            lookup[(surah["id"], verse["id"])] = verse.get("translation", "")
    return lookup


quran = load_quran()
translations_en = load_translations_en()

search_term = st.text_input("Search for a word or phrase (Arabic)", placeholder="الله")

if search_term:
    st.subheader(f"Results for: {search_term}")
    term_norm = strip_diacritics(search_term)

    results = []
    for surah in quran:
        surah_num = surah.get('id', 0)
        surah_name = surah.get('name', '')
        for verse in surah.get('verses', []):
            verse_num = verse.get('id', 0)
            verse_text = verse.get('text', '')
            if term_norm in strip_diacritics(verse_text):
                results.append({
                    'surah': surah_num,
                    'surah_name': surah_name,
                    'verse': verse_num,
                    'text': verse_text
                })

    st.write(f"Found **{len(results)}** occurrences")

    for result in results:
        with st.expander(f"Surah {result['surah']} ({result['surah_name']}), Verse {result['verse']}"):
            st.markdown(
                f"<div dir='rtl' style='font-size:20px; background:#f9f5e7; padding:14px; "
                f"border-radius:8px; line-height:2;'>{result['text']}</div>",
                unsafe_allow_html=True,
            )
            tr = translations_en.get((result['surah'], result['verse']), "")
            if tr:
                st.markdown(
                    f"<div style='font-size:14px; color:#555; padding:6px 12px; "
                    f"background:#f0f4f8; border-radius:8px; margin-top:6px;'>"
                    f"🌍 <em>{tr}</em></div>",
                    unsafe_allow_html=True,
                )
