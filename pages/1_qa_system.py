import streamlit as st
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database import db
from datetime import datetime

st.set_page_config(page_title="Q&A System", page_icon="❓", layout="wide")

st.title("❓ Q&A System")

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
            # Simple check (in production, use proper auth)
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

# Browse questions
st.header("Browse Questions")

# Pagination
questions_per_page = 10
if 'page' not in st.session_state:
    st.session_state.page = 0

questions = db.get_all_questions(skip=st.session_state.page * questions_per_page, limit=questions_per_page)

for q in questions:
    with st.expander(f"❓ {q['question'][:100]}..."):
        st.markdown(f"**Category**: {q.get('category', 'N/A')}")
        st.markdown(f"**Source**: {q.get('source', 'N/A')}")
        
        # Get answers
        answers = db.get_answers_for_question(q['id'])
        
        st.markdown("### Answers")
        if answers:
            for ans in answers:
                # Highlight admin answers
                if ans.get('is_admin'):
                    st.success(f"✅ **Official Answer**: {ans['answer']}")
                else:
                    st.info(f"👤 {ans.get('user_id', 'Anonymous')}: {ans['answer']}")
        else:
            st.write("No answers yet")
        
        # Submit answer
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

# Pagination controls
col1, col2, col3 = st.columns([1, 2, 1])
with col1:
    if st.button("⬅️ Previous") and st.session_state.page > 0:
        st.session_state.page -= 1
        st.rerun()
with col3:
    if st.button("Next ➡️"):
        st.session_state.page += 1
        st.rerun()
