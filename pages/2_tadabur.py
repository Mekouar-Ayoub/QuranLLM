import streamlit as st
import sys
import os
import json
import re
import requests
import unicodedata

st.set_page_config(page_title="Tadabur - 3 Colonnes", page_icon="📖", layout="wide")

# ------------------------------------------------------------------------------
# 1. PATHS & NORMALISATION ROBUSTE
# ------------------------------------------------------------------------------
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_HEADERS = {'User-Agent': 'QuranLLM-Research/1.0 (educational project)'}

def strip_tashkeel(text: str) -> str:
    """
    Supprime tous les diacritiques (tashkeel) en utilisant unicodedata.
    """
    # On décompose les caractères (par ex. é → e + ́)
    normalized = unicodedata.normalize('NFKD', text)
    # On garde uniquement les caractères qui ne sont pas des "combining marks"
    stripped = ''.join(c for c in normalized if not unicodedata.combining(c))
    return stripped

def normalize_arabic_for_search(word: str) -> str:
    """
    Normalisation complète pour la recherche :
    - Suppression des diacritiques (tashkeel)
    - Conversion des variantes d'alif, ta marbuta, alef maksura
    """
    w = strip_tashkeel(word)
    w = w.replace('أ', 'ا').replace('إ', 'ا').replace('آ', 'ا')
    w = w.replace('ة', 'ه')
    w = w.replace('ى', 'ي')
    # Supprimer les espaces multiples
    return ' '.join(w.split()).strip()

def normalize_for_lookup(word: str) -> str:
    """Normalisation pour les dictionnaires locaux (moins agressive)."""
    w = strip_tashkeel(word)
    w = w.replace('ٰ', 'ا').replace('ٱ', 'ا')
    return w.strip()

# ------------------------------------------------------------------------------
# 2. RECHERCHE AVEC QURAN.COM API (v4) + ALQURAN.CLOUD
# ------------------------------------------------------------------------------
def search_quran_api(word, size=8):
    search_word = normalize_arabic_for_search(word)
    if not search_word:
        return {"total_results": 0, "results": []}

    search_url = "https://api.quran.com/api/v4/search"
    params = {"q": search_word, "page": 1, "per_page": size, "language": "en"}

    try:
        resp = requests.get(search_url, params=params, headers=_HEADERS, timeout=10)
        resp.raise_for_status()
        data = resp.json()
        search_data = data.get("search", {})
        total = search_data.get("total_results", 0)
        verses = search_data.get("results", [])
        results = []

        for verse_data in verses:
            verse_key = verse_data.get("verse_key")
            detail_url = f"https://api.alquran.cloud/v1/ayah/{verse_key}/editions/quran-uthmani,en.sahih,ar.muyassar,ar.qurtubi"
            detail_resp = requests.get(detail_url, headers=_HEADERS, timeout=10)
            detail_resp.raise_for_status()
            editions = detail_resp.json().get("data", [])

            result_item = {
                "verse_key": verse_key,
                "uthmani": "",
                "translation": "",
                "tafsir_ar": "",
                "tafsir_qurtubi": ""
            }

            for edition in editions:
                identifier = edition.get("edition", {}).get("identifier")
                if identifier == "quran-uthmani":
                    result_item["uthmani"] = edition.get("text", "").strip()
                elif identifier == "en.sahih":
                    result_item["translation"] = edition.get("text", "").strip()
                elif identifier == "ar.muyassar":
                    result_item["tafsir_ar"] = edition.get("text", "").strip()
                elif identifier == "ar.qurtubi":
                    result_item["tafsir_qurtubi"] = edition.get("text", "").strip()

            results.append(result_item)
            if len(results) >= size:
                break

        return {"total_results": total, "results": results}

    except Exception as e:
        st.warning(f"⚠️ Erreur API : {e}")
        return {"total_results": 0, "results": []}

# ------------------------------------------------------------------------------
# 3. CHARGEMENT DES DONNÉES LOCALES (inchangé)
# ------------------------------------------------------------------------------
@st.cache_data
def load_quran():
    with open(os.path.join(BASE_DIR, 'data', 'quran.json'), 'r', encoding='utf-8') as f:
        return json.load(f)

@st.cache_data
def load_translations_en():
    path = os.path.join(BASE_DIR, "data", "quran_en.json")
    if not os.path.exists(path):
        return {}
    with open(path, "r", encoding='utf-8') as f:
        data = json.load(f)
    lookup = {}
    for surah in data:
        for verse in surah.get("verses", []):
            lookup[(surah["id"], verse["id"])] = verse.get("translation", "")
    return lookup

@st.cache_data
def load_root_meanings():
    try:
        with open(os.path.join(BASE_DIR, 'data', 'root_meanings.json'), 'r', encoding='utf-8') as f:
            return json.load(f)
    except FileNotFoundError:
        return {}

ROOTS_LEXICON = load_root_meanings()
quran = load_quran()
translations_en = load_translations_en()

def get_meaning_from_json(word):
    normalized = normalize_for_lookup(word.strip())
    entry = ROOTS_LEXICON.get(normalized)
    if entry:
        return {'root': entry.get('root', ''), 'meaning': entry.get('meaning', '')}
    return None

# ------------------------------------------------------------------------------
# 4. WIKTIONNAIRE (DÉFINITIONS) – inchangé
# ------------------------------------------------------------------------------
def _get_ar_wikitext(title: str) -> str | None:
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
    clean = normalize_for_lookup(word)
    content = _get_ar_wikitext(clean)
    if not content:
        return []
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

# ------------------------------------------------------------------------------
# 5. RECHERCHE LOCALE DANS LE CORAN
# ------------------------------------------------------------------------------
def search_quran_word(word: str, limit: int = 5) -> list:
    w_norm = normalize_for_lookup(word)
    results = []
    for surah in quran:
        for verse in surah.get('verses', []):
            text = verse.get('text', '')
            if w_norm in normalize_for_lookup(text):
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

# ------------------------------------------------------------------------------
# 6. INTERFACE 3 COLONNES
# ------------------------------------------------------------------------------
st.title("📖 Tadabur — Analyse en 3 colonnes")
st.markdown("---")

word = st.text_input("🔍 Entrez un mot arabe", placeholder="الرحمن", key="word_input")

if word:
    @st.cache_data(show_spinner=False, ttl=3600)
    def _fetch_local(word: str):
        return {
            "wiktionary_ar": fetch_arabic_definition(word),
            "wiktionary_en": fetch_english_definition(word),
            "lexicon": get_meaning_from_json(word),
            "quran_local": search_quran_word(word),
        }

    @st.cache_data(show_spinner=False, ttl=3600)
    def _fetch_quran_api(word: str):
        return search_quran_api(word, size=8)

    local_data = _fetch_local(word)
    with st.spinner("🌐 Interrogation des APIs Quran..."):
        api_response = _fetch_quran_api(word)
    api_results = api_response.get("results", [])

    col1, col2, col3 = st.columns(3, gap="large")

    # -------------------- COLONNE 1 : LOCAL --------------------
    with col1:
        st.markdown("#### 📕 1) Dictionnaires locaux")
        st.caption("Wiktionnaire (ar/en) + Lexique racine")

        if local_data["wiktionary_ar"]:
            st.markdown("**🇸🇦 المعجم العربي**")
            for d in local_data["wiktionary_ar"][:3]:
                st.markdown(
                    f"<div dir='rtl' style='font-size:15px; background:#fff8e1; "
                    f"padding:8px 12px; border-right:4px solid #f9a825; "
                    f"border-radius:0 6px 6px 0; margin-bottom:4px;'>{d}</div>",
                    unsafe_allow_html=True,
                )
        else:
            st.info("Aucune définition arabe trouvée.")

        if local_data["wiktionary_en"]:
            st.markdown("**🇬🇧 English Wiktionary**")
            for pos, defn in local_data["wiktionary_en"][:3]:
                st.markdown(
                    f"<div style='font-size:13px; color:#333; padding:6px 10px; "
                    f"background:#f5f5f5; border-radius:6px; margin-bottom:4px;'>"
                    f"<em>{pos}</em> — {defn}</div>",
                    unsafe_allow_html=True,
                )
        else:
            st.info("Aucune définition anglaise trouvée.")

        if local_data["lexicon"]:
            st.markdown("**🔤 Lexique (Racine)**")
            st.markdown(f"**جذر :** `{local_data['lexicon']['root']}`")
            st.markdown(f"**المعنى :** {local_data['lexicon']['meaning']}")

        if local_data["quran_local"]:
            st.markdown(f"**📖 Versets locaux :** {len(local_data['quran_local'])}")
            for r in local_data["quran_local"][:3]:
                with st.expander(f"{r['surah_id']}:{r['verse_id']} — {r['surah_tr']}"):
                    st.markdown(
                        f"<div dir='rtl' style='font-size:16px; background:#f9f5e7; "
                        f"padding:8px; border-radius:6px;'>{r['text']}</div>",
                        unsafe_allow_html=True,
                    )
                    if r['translation']:
                        st.caption(f"🌍 {r['translation'][:140]}…")
        else:
            st.info("Aucun verset local contenant ce mot.")

    # -------------------- COLONNE 2 : QURAN.COM API --------------------
    with col2:
        st.markdown("#### 🌐 2) Quran.com (API officielle)")
        st.caption("api.quran.com — Recherche + Traduction")

        if not api_results:
            st.info("Aucun résultat trouvé sur Quran.com.")
        else:
            total = api_response.get("total_results", 0)
            st.markdown(f"**Total :** {total:,} • **Affiché :** {len(api_results)}")
            for r in api_results:
                with st.expander(f"﴿ {r['verse_key']} ﴾"):
                    verse_text = r.get("uthmani") or ""
                    st.markdown(
                        f"<div dir='rtl' style='font-size:18px; background:#eef7ff; "
                        f"padding:10px; border-radius:6px; line-height:2; text-align:right;'>"
                        f"﴿ {verse_text} ﴾</div>",
                        unsafe_allow_html=True,
                    )
                    if r.get("translation"):
                        st.markdown(
                            f"<div style='font-size:12px; color:#333; padding:6px 10px; "
                            f"background:#f0f4f8; border-radius:6px; margin-top:4px;'>"
                            f"🌍 <em>{r['translation'][:200]}…</em></div>",
                            unsafe_allow_html=True,
                        )
                    if r.get("tafsir_ar"):
                        st.markdown(
                            f"<div dir='rtl' style='font-size:13px; color:#1a1a1a; "
                            f"padding:8px 10px; background:#fdf6e3; "
                            f"border-right:3px solid #b58900; border-radius:0 6px 6px 0; "
                            f"margin-top:6px; line-height:1.7;'>"
                            f"📚 <strong>الميسر :</strong> {r['tafsir_ar'][:300]}{'…' if len(r['tafsir_ar']) > 300 else ''}"
                            f"</div>",
                            unsafe_allow_html=True,
                        )

    # -------------------- COLONNE 3 : QURTUBI --------------------
    with col3:
        st.markdown("#### 📜 3) Tafsir al-Qurtubi")
        st.caption("api.alquran.cloud/ar.qurtubi")

        if not api_results:
            st.info("Aucun verset à interpréter.")
        else:
            qurtubi_count = 0
            for r in api_results:
                qurtubi_text = r.get("tafsir_qurtubi", "")
                if not qurtubi_text:
                    continue
                qurtubi_count += 1
                with st.expander(f"﴿ {r['verse_key']} ﴾ — القرطبي"):
                    st.markdown(
                        f"<div dir='rtl' style='font-size:14px; color:#1a1a1a; "
                        f"padding:10px 12px; background:#f4ecdf; "
                        f"border-right:4px solid #8b4513; border-radius:0 6px 6px 0; "
                        f"line-height:1.9;'>"
                        f"<strong>تفسير القرطبي :</strong><br>{qurtubi_text}"
                        f"</div>",
                        unsafe_allow_html=True,
                    )
                    st.caption(
                        f"Source : api.alquran.cloud/v1/ayah/{r['verse_key']}/ar.qurtubi"
                    )
            if qurtubi_count == 0:
                st.info("Tafsir Qurtubi non disponible pour ces versets.")

else:
    st.info("👆 Saisissez un mot arabe pour voir l'analyse en 3 colonnes.")

st.markdown("---")
st.caption("🔎 Sources : Wiktionnaire • api.quran.com • api.alquran.cloud")