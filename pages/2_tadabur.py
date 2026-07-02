import streamlit as st
import sys
import os
import json
import re
import requests
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database import db

st.set_page_config(page_title="Tadabur", page_icon="📖", layout="wide")

st.title("📖 Tadabur - Word Definitions")
st.write("Explore word-by-word definitions from Arabic and English dictionaries")

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_HEADERS = {'User-Agent': 'QuranLLM-Research/1.0 (educational project)'}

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


def normalize_for_lookup(word: str) -> str:
    """Normalize Arabic word for dictionary lookup."""
    w = word.strip()
    w = w.replace('ٰ', 'ا').replace('ٱ', 'ا')
    return strip_diacritics(w)


@st.cache_data
def load_quran():
    with open(os.path.join(BASE_DIR, 'data', 'quran.json'), 'r', encoding='utf-8') as f:
        return json.load(f)


@st.cache_data
def load_translations_en():
    path = os.path.join(BASE_DIR, "data", "quran_en.json")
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


def _get_ar_wikitext(title: str) -> str | None:
    """Fetch raw wikitext from Arabic Wiktionary."""
    try:
        r = requests.get('https://ar.wiktionary.org/w/api.php',
            params={'action': 'query', 'titles': title, 'prop': 'revisions',
                    'rvprop': 'content', 'format': 'json', 'redirects': True},
            headers=_HEADERS, timeout=8)
        pages = r.json().get('query', {}).get('pages', {})
        for pid, page in pages.items():
            if pid != '-1':
                revs = page.get('revisions', [])
                if revs:
                    return revs[0].get('*', '')
    except Exception:
        pass
    return None


def _parse_arabic_defs(content: str) -> list:
    """Parse Arabic definitions from ar.wiktionary.org wikitext."""
    lines = content.split('\n')
    in_meanings = False
    definitions = []
    for line in lines:
        if 'المعاني' in line and line.startswith('==='):
            in_meanings = True
            continue
        if in_meanings and line.startswith('=='):
            break
        if in_meanings and line.startswith('# '):
            defn = line[2:]
            defn = re.sub(r'<ref[^>]*>.*?</ref>', '', defn)
            defn = re.sub(r'<ref[^/]*/>', '', defn)
            defn = re.sub(r'\{\{[^}]+\}\}', '', defn)
            defn = re.sub(r'\[\[([^\]|]+)\|?[^\]]*\]\]', r'\1', defn)
            defn = defn.strip()
            if defn and len(defn) > 3:
                definitions.append(defn)
    return definitions


def fetch_arabic_definition(word: str) -> list:
    """Fetch Arabic definitions from Arabic Wiktionary."""
    clean = normalize_for_lookup(word)
    content = _get_ar_wikitext(clean)
    if not content:
        return []

    # Disambiguation page — follow first Arabic link
    if 'هل تقصد' in content or '{{توضيح}}' in content:
        links = re.findall(r'\[\[([؀-ۿ]+)\]\]', content)
        for link in links:
            sub = _get_ar_wikitext(link)
            if sub:
                defs = _parse_arabic_defs(sub)
                if defs:
                    return defs
        return []

    return _parse_arabic_defs(content)


def _parse_english_defs(content: str) -> list:
    """Parse English definitions from en.wiktionary.org wikitext."""
    lines = content.split('\n')
    in_arabic = False
    definitions = []
    pos_label = ""
    for line in lines:
        if line.strip() == '==Arabic==':
            in_arabic = True
            continue
        if in_arabic and line.startswith('==') and not line.startswith('==='):
            break
        if in_arabic:
            if re.match(r'===+(Verb|Noun|Adjective|Adverb|Preposition|Particle|Root)===+', line):
                pos_label = re.sub(r'=+', '', line).strip()
            if line.startswith('# ') and not line.startswith('# {{'):
                defn = re.sub(r'\[\[([^\]|]+)\|?[^\]]*\]\]', r'\1', line[2:])
                defn = re.sub(r'\{\{[^}]+\}\}', '', defn).strip()
                defn = re.sub(r"'''+", '', defn).strip()
                if defn:
                    definitions.append((pos_label, defn))
    return definitions


def fetch_english_definition(word: str) -> list:
    """Fetch English definitions from English Wiktionary."""
    clean = normalize_for_lookup(word)
    candidates = [clean]
    for prefix in ('ال', 'أل', 'إل'):
        if clean.startswith(prefix):
            candidates.append(clean[len(prefix):])
            break
    for prefix in ('ن', 'ي', 'ت', 'أ'):
        stem = clean[len(prefix):]
        if len(stem) >= 3 and stem not in candidates:
            candidates.append(stem)

    for candidate in candidates:
        try:
            r = requests.get('https://en.wiktionary.org/w/api.php',
                params={'action': 'query', 'titles': candidate, 'prop': 'revisions',
                        'rvprop': 'content', 'format': 'json'},
                headers=_HEADERS, timeout=8)
            pages = r.json().get('query', {}).get('pages', {})
            for pid, page in pages.items():
                if pid != '-1':
                    revs = page.get('revisions', [])
                    if revs:
                        defs = _parse_english_defs(revs[0].get('*', ''))
                        if defs:
                            return defs
        except Exception:
            pass
    return []


def search_quran_word(word: str, limit: int = 5) -> list:
    """Find verses containing the given Arabic word."""
    w_norm = strip_diacritics(word.strip().replace('ٰ', 'ا').replace('ٱ', 'ا'))
    results = []
    for surah in quran:
        for verse in surah.get('verses', []):
            text = verse.get('text', '')
            if w_norm in strip_diacritics(text.replace('ٰ', 'ا').replace('ٱ', 'ا')):
                key = (surah.get('id'), verse.get('id'))
                results.append({
                    'surah_id': surah.get('id'),
                    'surah_name': surah.get('name'),
                    'surah_tr': surah.get('transliteration', ''),
                    'verse_id': verse.get('id'),
                    'text': text,
                    'translation': translations_en.get(key, ''),
                })
                if len(results) >= limit:
                    return results
    return results


# Admin panel
if st.session_state.get("is_admin"):
    with st.expander("🔑 Admin Panel - Pending Definitions"):
        pending = db.get_pending_definitions()
        if pending:
            for defn in pending:
                st.markdown(f"**Word**: {defn.get('word', '')}")
                st.markdown(f"**Language**: {defn.get('language', '')}")
                st.write(f"**Definition**: {defn.get('definition', '')}")
                st.caption(f"By: {defn.get('user_id', '')}")
                if st.button("✅ Approve", key=f"appdef_{defn.get('_id')}"):
                    db.approve_definition(str(defn.get("_id")))
                    st.success("Approved!")
                    st.rerun()
                st.markdown("---")
        else:
            st.info("No pending definitions")

# Search
word = st.text_input("Enter an Arabic word", placeholder="صبر")

if word:
    st.subheader(f"Definitions for: {word}")

    # Fetch both dictionaries in parallel
    with st.spinner("Searching dictionaries..."):
        ar_defs = fetch_arabic_definition(word)
        en_defs = fetch_english_definition(word)

    # Display definitions
    if ar_defs or en_defs:
        st.markdown("#### 📚 Dictionary (Wiktionary)")

        # Pair Arabic and English definitions together
        max_defs = max(len(ar_defs), len(en_defs) if en_defs else 0)
        shown = 0
        for i in range(min(max_defs, 5)):
            ar_text = ar_defs[i] if i < len(ar_defs) else None
            en_pair = en_defs[i] if en_defs and i < len(en_defs) else None

            # Arabic definition on top (RTL, yellow)
            if ar_text:
                st.markdown(
                    f"<div dir='rtl' style='font-size:18px; background:#fff8e1; "
                    f"padding:10px 16px; border-right:4px solid #f9a825; "
                    f"border-radius:0 8px 8px 0; margin-bottom:4px;'>"
                    f"🇸🇦 {ar_text}</div>",
                    unsafe_allow_html=True,
                )
            # English definition below (LTR, grey)
            if en_pair:
                pos, en_text = en_pair
                st.markdown(
                    f"<div style='font-size:15px; color:#444; padding:8px 16px; "
                    f"background:#f5f5f5; border-radius:8px; margin-bottom:12px;'>"
                    f"🇬🇧 <em>{pos}</em> — {en_text}</div>",
                    unsafe_allow_html=True,
                )
            elif ar_text:
                st.markdown("<div style='margin-bottom:12px;'></div>", unsafe_allow_html=True)
            shown += 1

        if shown == 0:
            st.info("No definition found in dictionary for this word.")
    else:
        st.info("No definition found in dictionary for this word.")

    st.markdown("---")

    # Quranic context
    st.markdown("#### 📖 Quranic Context")
    quran_results = search_quran_word(word)
    if quran_results:
        st.write(f"Found in **{len(quran_results)}** verse(s):")
        for r in quran_results:
            with st.expander(f"Surah {r['surah_id']} — {r['surah_name']} ({r['surah_tr']}), Verse {r['verse_id']}"):
                st.markdown(
                    f"<div dir='rtl' style='font-size:20px; background:#f9f5e7; padding:14px; "
                    f"border-radius:8px; line-height:2;'>{r['text']}</div>",
                    unsafe_allow_html=True,
                )
                if r['translation']:
                    st.markdown(
                        f"<div style='font-size:14px; color:#555; padding:6px 12px; "
                        f"background:#f0f4f8; border-radius:8px; margin-top:6px;'>"
                        f"🌍 <em>{r['translation']}</em></div>",
                        unsafe_allow_html=True,
                    )
    else:
        st.write("This word was not found directly in the Quran.")

    st.markdown("---")

    # Community definitions
    lang = st.selectbox("Filter community definitions by language", ["All", "ar", "en", "fr"])
    lang_filter = None if lang == "All" else lang
    community_defs = db.get_definitions(word, language=lang_filter)
    if community_defs:
        st.markdown("#### 👥 Community Definitions")
        for defn in community_defs:
            st.info(f"**{defn['language'].upper()}**: {defn['definition']}")
            st.caption(f"By: {defn['user_id']}")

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
