import streamlit as st
import sys
import os
import re
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database import db

st.set_page_config(page_title="Tajwid", page_icon="🔢", layout="wide")

st.title("🔢 Tajwid - Numerical Analysis")
st.write("Calculate numerical values of Arabic letters (Abjad)")

# Get Tajwid mapping
mapping_doc = db.get_tajwid_mapping()
mapping = mapping_doc.get('mappings', {})

# Reverse mapping: number -> list of letters
reverse_mapping = {}
for letter, value in mapping.items():
    reverse_mapping.setdefault(value, []).append(letter)

# ── Display mapping ────────────────────────────────────────────────────────────
with st.expander("View Letter-Number Mapping"):
    cols = st.columns(5)
    for idx, (letter, value) in enumerate(mapping.items()):
        with cols[idx % 5]:
            st.write(f"{letter} = {value}")

# ── Calculate ──────────────────────────────────────────────────────────────────
text = st.text_area("Enter Arabic text", placeholder="بسم الله الرحمن الرحيم")

if text:
    total = 0
    breakdown = []

    for char in text:
        if char in mapping:
            value = mapping[char]
            total += value
            breakdown.append((char, value))

    st.subheader(f"Total Value: {total}")

    if breakdown:
        st.write("Breakdown: " + " + ".join(f"{ch}({v})" for ch, v in breakdown))

    st.info("This is based on the Abjad numeral system used in Arabic gematria")

st.markdown("---")

# ── Personal Assistant ─────────────────────────────────────────────────────────
st.header("🤖 Tajwid Assistant")
st.write("Ask the assistant about Abjad values — answers in Arabic and English")

# Initialize chat history
if 'tajwid_chat' not in st.session_state:
    st.session_state.tajwid_chat = []


def calculate_abjad(text: str):
    """Calculate Abjad value and return total + breakdown."""
    total = 0
    breakdown = []
    for char in text:
        if char in mapping:
            total += mapping[char]
            breakdown.append((char, mapping[char]))
    return total, breakdown


def find_letters_for_number(n: int):
    """Find Arabic letters that have this exact value."""
    return reverse_mapping.get(n, [])


def find_words_summing_to(n: int, words: list):
    """From a list of Arabic words, find those whose Abjad sum equals n."""
    matches = []
    for w in words:
        total, _ = calculate_abjad(w)
        if total == n:
            matches.append(w)
    return matches


# Common Arabic words for number lookup
COMMON_WORDS = [
    "الله", "محمد", "القرآن", "الإسلام", "النبي", "الرحمن", "الرحيم",
    "الملك", "السلام", "العلم", "النور", "الحق", "الصبر", "الإيمان",
    "بسم", "الحمد", "رب", "العالمين", "صراط", "المستقيم"
]


def assistant_respond(user_input: str):
    """
    Rule-based assistant that responds in Arabic and English.
    Handles:
    - Arabic text → calculate Abjad value
    - Number input → find matching letters/words
    - Questions about specific words/letters
    """
    user_input = user_input.strip()

    # Detect if input is a number
    if re.match(r'^\d+$', user_input):
        n = int(user_input)
        letters = find_letters_for_number(n)
        word_matches = find_words_summing_to(n, COMMON_WORDS)

        ar_response = f"**القيمة العددية {n}:**\n\n"
        en_response = f"**Abjad value {n}:**\n\n"

        if letters:
            ar_response += f"الحروف التي تساوي {n}: **{'، '.join(letters)}**\n\n"
            en_response += f"Letters with value {n}: **{', '.join(letters)}**\n\n"
        else:
            ar_response += f"لا يوجد حرف واحد بهذه القيمة.\n\n"
            en_response += f"No single letter has this value.\n\n"

        if word_matches:
            ar_response += f"كلمات شائعة مجموعها {n}: **{'، '.join(word_matches)}**"
            en_response += f"Common words summing to {n}: **{', '.join(word_matches)}**"
        else:
            ar_response += f"لا توجد كلمات شائعة في قائمتنا بهذا المجموع."
            en_response += f"No common words in our list sum to this value."

        return ar_response, en_response

    # Detect if input contains Arabic text
    arabic_chars = [c for c in user_input if '؀' <= c <= 'ۿ']
    if arabic_chars:
        total, breakdown = calculate_abjad(user_input)

        if not breakdown:
            ar_response = "لم يتم التعرف على أي حرف عربي في النص المُدخل."
            en_response = "No recognized Arabic letters found in the input."
            return ar_response, en_response

        # Build detailed breakdown
        detail_ar = " + ".join(f"{ch}({v})" for ch, v in breakdown)
        detail_en = " + ".join(f"{ch}({v})" for ch, v in breakdown)

        ar_response = (
            f"**القيمة الأبجدية للنص: \"{user_input}\"**\n\n"
            f"**التفصيل:** {detail_ar}\n\n"
            f"**المجموع الكلي: {total}**\n\n"
            f"في نظام الأبجد، كل حرف عربي له قيمة عددية معينة. "
            f"مجموع هذا النص هو **{total}**."
        )
        en_response = (
            f"**Abjad value for: \"{user_input}\"**\n\n"
            f"**Breakdown:** {detail_en}\n\n"
            f"**Total: {total}**\n\n"
            f"In the Abjad system, each Arabic letter has a numerical value. "
            f"The sum of this text is **{total}**."
        )

        # Diacritics (harakat) are expected to not have Abjad values — silently ignored

        return ar_response, en_response

    # General questions / help
    ar_response = (
        "**مرحباً! أنا مساعد التجويد العددي.**\n\n"
        "يمكنني مساعدتك في:\n"
        "- **حساب القيمة الأبجدية** — أدخل أي نص عربي\n"
        "- **البحث عن حروف لرقم معين** — أدخل رقماً مثل: 786\n"
        "- **تحليل كلمة** — مثال: الله، محمد، القرآن"
    )
    en_response = (
        "**Hello! I am the Abjad numerical assistant.**\n\n"
        "I can help you with:\n"
        "- **Calculate Abjad value** — enter any Arabic text\n"
        "- **Find letters for a number** — enter a number like: 786\n"
        "- **Analyze a word** — example: الله, محمد, القرآن"
    )
    return ar_response, en_response


# Chat input
user_msg = st.chat_input("Ask about Abjad values... (Arabic text or a number)")

if user_msg:
    ar_resp, en_resp = assistant_respond(user_msg)
    st.session_state.tajwid_chat.append({
        "user": user_msg,
        "ar": ar_resp,
        "en": en_resp,
    })

# Display chat history
for msg in st.session_state.tajwid_chat:
    with st.chat_message("user"):
        st.write(msg["user"])
    with st.chat_message("assistant"):
        # Arabic response (RTL)
        st.markdown(
            f"<div dir='rtl' style='background:#fff8e1; padding:12px 16px; "
            f"border-right:4px solid #f9a825; border-radius:0 8px 8px 0; "
            f"margin-bottom:8px; font-size:16px;'>{msg['ar']}</div>",
            unsafe_allow_html=True,
        )
        # English response (LTR)
        st.markdown(
            f"<div style='background:#f0f4f8; padding:12px 16px; "
            f"border-left:4px solid #2196f3; border-radius:8px 0 0 8px; "
            f"font-size:15px;'>{msg['en']}</div>",
            unsafe_allow_html=True,
        )

if not st.session_state.tajwid_chat:
    st.info("💬 Type Arabic text or a number in the chat box below to get started.")
    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown("**Example:** `بسم الله`")
    with col2:
        st.markdown("**Example:** `786`")
    with col3:
        st.markdown("**Example:** `الله`")
