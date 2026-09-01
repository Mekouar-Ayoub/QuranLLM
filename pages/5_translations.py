import streamlit as st
import json
import os
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database import db

st.set_page_config(page_title="Translations", page_icon="🌍", layout="wide")

st.title("🌍 Translations Browser")
st.write("Browse and contribute translations")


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

# Surah selector
surah_names = [f"{s.get('id', 0)}. {s.get('name', '')}" for s in quran]
selected_surah = st.selectbox("Select Surah", surah_names)
surah_num = int(selected_surah.split('.')[0])

surah = next((s for s in quran if s.get('id') == surah_num), None)

if surah:
    st.subheader(f"Surah {surah_num}: {surah.get('name', '')}")

    verses = surah.get('verses', [])
    verse_num = st.number_input("Verse Number", min_value=1, max_value=len(verses), value=1)

    verse = verses[verse_num - 1] if verse_num <= len(verses) else None

    if verse:
        # Display Arabic
        st.markdown(
            f"<div dir='rtl' style='font-size:24px; background:#f0f0f0; padding:15px; border-radius:5px;'>"
            f"{verse.get('text', '')}</div>",
            unsafe_allow_html=True,
        )

        st.markdown("---")
        st.subheader("Translations")

        # English translation (Sahih International)
        en_tr = translations_en.get((surah_num, verse_num), "")
        if en_tr:
            st.success(f"🌍 **English (Sahih International):** {en_tr}")

        # Community translations from DB
        community = db.get_translations(surah_num, verse_num)
        if community:
            for trans in community:
                st.info(f"**{trans['language'].upper()}**: {trans['text']}")
        elif not en_tr:
            st.write("No translations available yet")

        st.markdown("---")
        st.subheader("Contribute Translation")

        if 'user' in st.session_state and st.session_state.user:
            lang = st.selectbox("Language", ["fr", "ar", "es", "de", "ur", "id"])
            trans_text = st.text_area("Translation")

            if st.button("Submit Translation"):
                if trans_text:
                    db.add_translation(surah_num, verse_num, lang, trans_text, st.session_state.user)
                    st.success("Translation submitted for admin approval!")
        else:
            st.warning("Please login to contribute translations")
