import streamlit as st
import sys
import os
import json

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database import db
from utils.islamic_qa import (
    detect_language, detect_theme, search_quran, search_hadiths,
    generate_answer, to_arabic_numerals, DEFAULT_THEME,
    is_islamic_question, fallback_response,
)

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

st.set_page_config(page_title="Q&A System", page_icon="❓", layout="wide")
st.title("❓ Q&A System")


@st.cache_data
def load_quran():
    with open(os.path.join(BASE_DIR, "data", "quran.json"), encoding="utf-8") as f:
        return json.load(f)


@st.cache_data
def load_quran_en():
    path = os.path.join(BASE_DIR, "data", "quran_en.json")
    if not os.path.exists(path):
        return [], {}
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    lookup = {}
    for surah in data:
        for verse in surah.get("verses", []):
            lookup[(surah["id"], verse["id"])] = verse.get("translation", "")
    return data, lookup


quran = load_quran()
quran_en_data, translations_en = load_quran_en()

# ── Authentication ────────────────────────────────────────────────────────────
if "user" not in st.session_state:
    st.session_state.user = None
    st.session_state.is_admin = False

with st.sidebar:
    if st.session_state.user is None:
        st.subheader("Login")
        username = st.text_input("Username")
        password = st.text_input("Password", type="password")
        if st.button("Login"):
            if username == "admin" and password == "admin123":
                st.session_state.user = username
                st.session_state.is_admin = True
                st.success("Logged in as Admin!")
            else:
                st.session_state.user = username
                st.session_state.is_admin = False
                st.success(f"Logged in as {username}")
            st.rerun()
    else:
        st.write(f"👤 **{st.session_state.user}**")
        if st.session_state.is_admin:
            st.write("🔑 Admin")
        if st.button("Logout"):
            st.session_state.user = None
            st.session_state.is_admin = False
            st.rerun()

# ── Admin panel ───────────────────────────────────────────────────────────────
if st.session_state.is_admin:
    with st.expander("🔑 Admin Panel - Pending Answers"):
        pending = db.get_pending_answers()
        if pending:
            for answer in pending:
                st.markdown(f"**Question ID**: {answer['question_id']}")
                st.write(f"**Answer**: {answer['answer']}")
                st.write(f"**By**: {answer['user_id']}")
                col1, _ = st.columns([1, 4])
                with col1:
                    if st.button(f"✅ Approve", key=f"approve_{answer['_id']}"):
                        db.approve_answer(str(answer["_id"]))
                        st.success("Approved!")
                        st.rerun()
                st.markdown("---")
        else:
            st.info("No pending answers")

# ── DB lookup (TF-IDF cosine similarity) ─────────────────────────────────────
_DB_Q_CACHE: dict = {"questions": [], "embeddings": None}
_DB_THRESHOLD = 0.55   # semantic similarity — much stricter than the old TF-IDF 0.10


def find_db_answer(question: str):
    """
    Return (db_match, db_answers, db_score) using SBERT semantic similarity.
    Only answered questions are searched. Threshold 0.55 prevents mismatches.
    """
    try:
        import numpy as np
        from sklearn.metrics.pairwise import cosine_similarity
        from utils.islamic_qa import _load_sbert

        answered = [q for q in db.get_all_questions(skip=0, limit=5000)
                    if db.get_answers_for_question(q["id"], approved_only=False)]
        if not answered:
            return None, [], 0.0

        texts = [q["question"] for q in answered]

        # Re-encode only if corpus changed
        if _DB_Q_CACHE["embeddings"] is None or len(_DB_Q_CACHE["questions"]) != len(texts):
            model = _load_sbert()
            _DB_Q_CACHE["embeddings"] = model.encode(texts, convert_to_numpy=True)
            _DB_Q_CACHE["questions"] = texts

        model = _load_sbert()
        q_emb = model.encode([question], convert_to_numpy=True)
        sims = cosine_similarity(q_emb, _DB_Q_CACHE["embeddings"])[0]
        best_idx = int(sims.argmax())
        score = float(sims[best_idx])

        if score >= _DB_THRESHOLD:
            match = answered[best_idx]
            answers = db.get_answers_for_question(match["id"], approved_only=False)
            return match, answers, score
    except Exception:
        pass
    return None, [], 0.0

# ── Page header ───────────────────────────────────────────────────────────────
st.markdown(
    "<div style='text-align:center; padding:20px 0 10px;'>"
    "<h2 style='color:#1a237e;'>🕌 Assistant Islamique</h2>"
    "<p style='color:#555; font-size:16px;'>"
    "Posez une question sur l'islam — le modèle répond en s'appuyant sur le Coran et la base de connaissances islamique."
    "</p></div>",
    unsafe_allow_html=True,
)

user_question = st.text_input(
    "Votre question",
    placeholder="Ex : Que dit le Coran sur la patience ? Que faire si on oublie une rakaa ?",
    label_visibility="collapsed",
)

if not user_question:
    st.stop()

# ── Islamic question guard ────────────────────────────────────────────────────
if not is_islamic_question(user_question):
    lang = detect_language(user_question)
    msg = {
        "fr": "❌ Cet assistant répond uniquement aux questions islamiques (Coran, prière, fiqh, foi, etc.). Veuillez poser une question en rapport avec l'islam.",
        "ar": "❌ هذا المساعد يجيب فقط على الأسئلة الإسلامية. يرجى طرح سؤال متعلق بالإسلام.",
    }.get(lang, "❌ This assistant only answers Islamic questions (Quran, prayer, fiqh, faith, etc.). Please ask a question related to Islam.")
    st.warning(msg)
    st.stop()

# ── Search ────────────────────────────────────────────────────────────────────
_verse_score_out: list = []
with st.spinner("Recherche dans le Coran, les hadiths et la base de connaissances..."):
    verse_results = search_quran(user_question, quran, quran_en_data, translations_en,
                                 _score_out=_verse_score_out)
    db_match, db_answers, db_score = find_db_answer(user_question)
    hadith_result = search_hadiths(user_question)

_verse_score = _verse_score_out[0] if _verse_score_out else None
_hadith_score = hadith_result.get("semantic_score") if hadith_result else None

verse_context = verse_results[0].get("translation", "") if verse_results else ""
db_context = " ".join(a["answer"] for a in db_answers[:2] if a.get("answer")) if db_answers else ""
lang = detect_language(user_question)

# ── Retrieval scores (admin debug only) ──────────────────────────────────────
if st.session_state.is_admin:
    with st.expander("🔍 Scores de récupération (debug)", expanded=False):
        col1, col2, col3 = st.columns(3)
        _THRESHOLD_VERSE = 0.52
        _THRESHOLD_HADITH = 0.55
        _THRESHOLD_DB = 0.55
        with col1:
            st.metric("Verset Coran", f"{_verse_score:.3f}" if _verse_score is not None else "—",
                      delta=f"seuil {_THRESHOLD_VERSE}",
                      delta_color="normal" if (_verse_score or 0) >= _THRESHOLD_VERSE else "inverse")
        with col2:
            st.metric("Hadith", f"{_hadith_score:.3f}" if _hadith_score is not None else "—",
                      delta=f"seuil {_THRESHOLD_HADITH}",
                      delta_color="normal" if (_hadith_score or 0) >= _THRESHOLD_HADITH else "inverse")
        with col3:
            st.metric("Base de connaissances", f"{db_score:.3f}" if db_score else "—",
                      delta=f"seuil {_THRESHOLD_DB}",
                      delta_color="normal" if db_score >= _THRESHOLD_DB else "inverse")

st.markdown("---")
st.markdown("### 💬 Réponse islamique")

# ── LLM answer — skipped when DB has a confident match (avoids hallucination) ──
_DB_CONFIDENT = db_context and db_score >= _DB_THRESHOLD
ai_answer = None
answer_source = None
if not _DB_CONFIDENT:
    with st.spinner("⏳ Génération de la réponse..."):
        result = generate_answer(user_question, verse_context, db_context)
        if result:
            answer_source, ai_answer = result

BADGE_MAP = {
    "gpt2-quran": "🤖 GPT-2 Quran (local)",
    "llama-quran": "🤖 LLaMA Quran (local)",
}

# ── Primary answer block ──────────────────────────────────────────────────────
db_shown_as_primary = False

if ai_answer:
    st.markdown(
        f"<div style='background:#1a237e;color:white;padding:20px 24px;"
        f"border-radius:10px;font-size:17px;line-height:1.8;margin-bottom:4px;'>"
        f"{ai_answer}</div>",
        unsafe_allow_html=True,
    )
    st.caption(BADGE_MAP.get(answer_source, f"🤖 {answer_source}"))

elif db_context:
    db_shown_as_primary = True
    label = {"fr": "Réponse islamique :", "ar": "الإجابة الإسلامية :"}.get(lang, "Islamic answer:")
    st.markdown(
        f"<div style='background:#1a237e;color:white;padding:20px 24px;"
        f"border-radius:10px;font-size:17px;line-height:1.9;margin-bottom:4px;'>"
        f"<strong>{label}</strong><br><br>{db_context}</div>",
        unsafe_allow_html=True,
    )
    st.caption("📚 Source : base de connaissances islamique")

elif verse_context:
    _theme_name, _theme = detect_theme(user_question, verse_context)
    if lang == "fr":
        label, explain_label = "Le Coran dit (traduction) :", "Explication :"
        explanation = _theme.get("action_fr", _theme.get("action_en", ""))
    elif lang == "ar":
        label, explain_label = "قال الله تعالى (ترجمة) :", "الشرح :"
        explanation = _theme.get("action_ar", "")
    else:
        label, explain_label = "The Quran says:", "Explanation:"
        explanation = _theme.get("action_en", "")
    body = f"<strong>{label}</strong><br><em>{verse_context}</em>"
    if explanation:
        body += f"<br><br><strong>{explain_label}</strong><br>{explanation}"
    st.markdown(
        f"<div style='background:#1b5e20;color:white;padding:20px 24px;"
        f"border-radius:10px;font-size:17px;line-height:1.8;margin-bottom:14px;'>"
        f"{body}</div>",
        unsafe_allow_html=True,
    )

else:
    # Always produce an answer — never show "no source found"
    _theme_name, _theme = detect_theme(user_question, "")
    if _theme_name != "general":
        answer_text = _theme.get(f"action_{lang}", _theme.get("action_en", ""))
    else:
        answer_text = fallback_response(user_question, lang)

    label_map = {
        "fr": "Réponse islamique :",
        "ar": "الإجابة الإسلامية :",
    }
    label = label_map.get(lang, "Islamic answer:")
    st.markdown(
        f"<div style='background:#1a237e;color:white;padding:20px 24px;"
        f"border-radius:10px;font-size:17px;line-height:1.8;margin-bottom:14px;'>"
        f"<strong>{label}</strong><br><br>{answer_text}</div>",
        unsafe_allow_html=True,
    )
    st.caption("ℹ️ Pour une fatwa précise, consultez un savant islamique qualifié.")

# ── Quranic verse ─────────────────────────────────────────────────────────────
st.markdown(
    '<link href="https://fonts.googleapis.com/css2?family=Amiri+Quran&family=Amiri:ital@0;1&display=swap" rel="stylesheet">',
    unsafe_allow_html=True,
)

if verse_results:
    best = verse_results[0]
    is_related = best.get("is_related", False)
    ref = f"Sourate {best['surah_id']} ({best['surah_name']}), Verset {best['verse_id']}"
    icon = "🔗 Verset lié —" if is_related else "📖"
    st.markdown(f"**{icon} {ref}**")
    verse_num_ar = to_arabic_numerals(best["verse_id"])
    st.markdown(
        f"<div dir='rtl' style='font-family:\"Amiri Quran\",\"Amiri\",serif;"
        f"font-size:22px;background:#f9f5e7;padding:18px 20px;"
        f"border-radius:8px;line-height:2.6;text-align:right;'>"
        f"{best['text']} ۝{verse_num_ar}</div>",
        unsafe_allow_html=True,
    )
    st.markdown(
        f"<div style='font-size:15px;color:#333;padding:10px 14px;"
        f"background:#e8f4e8;border-left:4px solid #4caf50;"
        f"border-radius:0 8px 8px 0;margin-top:8px;'>"
        f"<strong>Traduction (Sahih International) :</strong> {best.get('translation','')}</div>",
        unsafe_allow_html=True,
    )

# ── DB source line (only when not already shown as primary) ───────────────────
if db_match and db_answers and not db_shown_as_primary:
    q_text = db_match["question"].replace("\r", "").replace("\n", " ").strip()
    st.markdown(
        f"<div style='font-size:13px;color:#888;margin-top:10px;'>"
        f"📚 Source : <em>{q_text}</em></div>",
        unsafe_allow_html=True,
    )

# ── Hadith block ───────────────────────────────────────────────────────────────
if hadith_result:
    collection = hadith_result.get("collection_name", "")
    hadith_num = hadith_result.get("id", "")
    hadith_text = hadith_result.get("text", "")
    grade = hadith_result.get("grade", "")
    score = hadith_result.get("semantic_score", "")

    st.markdown("---")
    header = f"📜 Hadith — {collection} #{hadith_num}"
    if grade:
        header += f" *(grade : {grade})*"
    st.markdown(f"**{header}**")
    st.markdown(
        f"<div style='background:#fff8e1;border-left:4px solid #f59f00;"
        f"padding:14px 18px;border-radius:0 8px 8px 0;font-size:15px;"
        f"line-height:1.8;color:#333;margin-bottom:8px;'>"
        f"{hadith_text}</div>",
        unsafe_allow_html=True,
    )
    if hadith_result.get("arabic"):
        st.markdown(
            f"<div dir='rtl' style='font-family:\"Amiri\",serif;font-size:18px;"
            f"background:#fef9ec;padding:12px 16px;border-radius:8px;"
            f"line-height:2.4;text-align:right;color:#555;margin-top:6px;'>"
            f"{hadith_result['arabic']}</div>",
            unsafe_allow_html=True,
        )
    st.caption(f"📖 Source : {collection} | Similarité sémantique : {score}")
