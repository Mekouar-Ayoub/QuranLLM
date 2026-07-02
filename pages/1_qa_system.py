import streamlit as st
import sys
import os
import json
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database import db

st.set_page_config(page_title="Q&A System", page_icon="❓", layout="wide")

st.title("❓ Q&A System")

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


@st.cache_data
def load_quran():
    with open(os.path.join(BASE_DIR, "data", "quran.json"), "r", encoding="utf-8") as f:
        return json.load(f)


@st.cache_data
def load_quran_en():
    path = os.path.join(BASE_DIR, "data", "quran_en.json")
    if not os.path.exists(path):
        return [], {}
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    lookup = {}
    for surah in data:
        for verse in surah.get("verses", []):
            lookup[(surah["id"], verse["id"])] = verse.get("translation", "")
    return data, lookup


quran = load_quran()
quran_en_data, translations_en = load_quran_en()

# Simple authentication (session state)
if 'user' not in st.session_state:
    st.session_state.user = None
    st.session_state.is_admin = False

# Login/Logout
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
                st.rerun()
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

# Admin panel
if st.session_state.is_admin:
    with st.expander("🔑 Admin Panel - Pending Answers"):
        pending = db.get_pending_answers()
        if pending:
            for answer in pending:
                st.markdown(f"**Question ID**: {answer['question_id']}")
                st.write(f"**Answer**: {answer['answer']}")
                st.write(f"**By**: {answer['user_id']}")
                col1, col2 = st.columns([1, 4])
                with col1:
                    if st.button(f"✅ Approve", key=f"approve_{answer['_id']}"):
                        db.approve_answer(str(answer['_id']))
                        st.success("Approved!")
                        st.rerun()
                st.markdown("---")
        else:
            st.info("No pending answers")


def search_quran_by_question(question: str):
    """
    Search Quran for verses relevant to the question.
    Searches: surah name, Arabic text keywords, English translation keywords.
    Returns list of matching verses with Arabic text + English translation.
    """
    q_lower = question.lower().replace("-", " ").replace("'", "").replace("'", "")
    keywords = [w for w in q_lower.split() if len(w) > 3]
    results = []
    seen = set()

    # 1. Surah name match
    for surah in quran:
        name_tr = surah.get("transliteration", "").lower().replace("-", " ").replace("'", "")
        name_ar = surah.get("name", "")
        surah_mentioned = (
            name_tr in q_lower
            or q_lower in name_tr
            or name_ar in question
            or any(
                name_word in q_lower or q_lower.find(name_word[:5]) != -1
                for name_word in name_tr.split()
                if len(name_word) > 4
            )
        )
        if surah_mentioned:
            for verse in surah.get("verses", [])[:7]:
                key = (surah.get("id"), verse.get("id"))
                if key not in seen:
                    seen.add(key)
                    results.append({
                        "surah_id": surah.get("id"),
                        "surah_name": surah.get("name"),
                        "surah_tr": surah.get("transliteration"),
                        "verse_id": verse.get("id"),
                        "text": verse.get("text", ""),
                        "translation": translations_en.get(key, ""),
                    })
            if results:
                return results

    # 2. English translation keyword search
    for surah in quran_en_data:
        sid = surah.get("id")
        surah_ar = next((s for s in quran if s.get("id") == sid), {})
        for verse in surah.get("verses", []):
            vid = verse.get("id")
            tr = verse.get("translation", "").lower()
            if any(kw in tr for kw in keywords):
                key = (sid, vid)
                if key not in seen:
                    seen.add(key)
                    ar_verse = next(
                        (v for v in surah_ar.get("verses", []) if v.get("id") == vid),
                        {}
                    )
                    results.append({
                        "surah_id": sid,
                        "surah_name": surah_ar.get("name", ""),
                        "surah_tr": surah_ar.get("transliteration", ""),
                        "verse_id": vid,
                        "text": ar_verse.get("text", ""),
                        "translation": verse.get("translation", ""),
                    })
                    if len(results) >= 5:
                        return results

    # 3. Arabic keyword search
    for surah in quran:
        for verse in surah.get("verses", []):
            text = verse.get("text", "")
            key = (surah.get("id"), verse.get("id"))
            if key not in seen and any(kw in text for kw in question.split() if len(kw) > 2):
                seen.add(key)
                results.append({
                    "surah_id": surah.get("id"),
                    "surah_name": surah.get("name"),
                    "surah_tr": surah.get("transliteration"),
                    "verse_id": verse.get("id"),
                    "text": text,
                    "translation": translations_en.get(key, ""),
                })
                if len(results) >= 5:
                    return results

    return results


# ── AI Q&A search ─────────────────────────────────────────────────────────────
st.header("🔍 Ask a Question about the Quran")
st.write("Ask a question and the system will search the Quran for relevant verses and provide an answer.")

user_question = st.text_input("Your question", placeholder="What does the Quran say about patience?")

if user_question:
    with st.spinner("Searching the Quran..."):
        verse_results = search_quran_by_question(user_question)

        db_match = None
        db_answers = []
        try:
            from sklearn.feature_extraction.text import TfidfVectorizer
            from sklearn.metrics.pairwise import cosine_similarity
            import numpy as np

            all_questions = db.get_all_questions(skip=0, limit=5000)
            if all_questions:
                texts = [q["question"] for q in all_questions]
                vec = TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 4))
                mat = vec.fit_transform(texts + [user_question])
                scores = cosine_similarity(mat[-1], mat[:-1])[0]
                best_idx = int(np.argmax(scores))
                if scores[best_idx] > 0.1:
                    db_match = all_questions[best_idx]
                    db_answers = db.get_answers_for_question(db_match["id"], approved_only=False)
        except Exception:
            pass

    # Show community answers from DB
    if db_match and db_answers:
        st.markdown("### 🤖 Answer from Knowledge Base")
        st.markdown(f"*Related question: {db_match['question']}*")
        for ans in db_answers:
            if ans.get("is_admin"):
                st.success(f"✅ **Official Answer:** {ans['answer']}")
            else:
                st.info(f"👤 **{ans.get('user_id', 'Anonymous')}:** {ans['answer']}")

    # Show Quran answer based on verses
    if verse_results:
        st.markdown("### 📖 Answer from the Quran")
        st.write(f"The Quran addresses this topic in the following verse(s):")
        for r in verse_results[:5]:
            st.markdown(
                f"**Surah {r['surah_id']} — {r['surah_name']} ({r['surah_tr']}), Verse {r['verse_id']}**"
            )
            # Arabic verse
            st.markdown(
                f"<div dir='rtl' style='font-size:22px; background:#f9f5e7; padding:16px; "
                f"border-radius:8px; line-height:2;'>{r['text']}</div>",
                unsafe_allow_html=True,
            )
            # English translation = the explanation/answer
            if r['translation']:
                st.markdown(
                    f"<div style='font-size:16px; color:#333; padding:12px 16px; "
                    f"background:#e8f4e8; border-left:4px solid #4caf50; "
                    f"border-radius:0 8px 8px 0; margin-bottom:6px;'>"
                    f"<strong>Meaning:</strong> {r['translation']}</div>",
                    unsafe_allow_html=True,
                )
            st.markdown("")

    if not verse_results and not db_answers:
        st.warning("No relevant verses found. Try rephrasing your question.")

st.markdown("---")

# Browse questions
st.header("Browse Questions")

questions_per_page = 10
if 'page' not in st.session_state:
    st.session_state.page = 0

questions = db.get_all_questions(skip=st.session_state.page * questions_per_page, limit=questions_per_page)

for q in questions:
    with st.expander(f"❓ {q['question'][:100]}..."):
        st.markdown(f"**Category**: {q.get('category', 'N/A')}")
        st.markdown(f"**Source**: {q.get('source', 'N/A')}")

        answers = db.get_answers_for_question(q['id'])

        st.markdown("### Answers")
        if answers:
            for ans in answers:
                if ans.get('is_admin'):
                    st.success(f"✅ **Official Answer**: {ans['answer']}")
                else:
                    st.info(f"👤 {ans.get('user_id', 'Anonymous')}: {ans['answer']}")
        else:
            st.write("No answers yet")

        if st.session_state.user:
            st.markdown("### Submit Your Answer")
            answer_text = st.text_area("Your answer", key=f"answer_{q['id']}")
            if st.button("Submit Answer", key=f"submit_{q['id']}"):
                if answer_text:
                    db.add_answer(
                        question_id=q['id'],
                        answer_text=answer_text,
                        user_id=st.session_state.user,
                        is_admin=st.session_state.is_admin
                    )
                    st.success("Answer submitted!")
                    st.rerun()
        else:
            st.warning("Please login to submit answers")

col1, col2, col3 = st.columns([1, 2, 1])
with col1:
    if st.button("⬅️ Previous") and st.session_state.page > 0:
        st.session_state.page -= 1
        st.rerun()
with col3:
    if st.button("Next ➡️"):
        st.session_state.page += 1
        st.rerun()
