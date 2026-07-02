import streamlit as st
from langdetect import detect
import locale

# Page Config
st.set_page_config(
    page_title="Quran Study Platform",
    page_icon="☪️",
    layout="wide"
)

# Detect user language
try:
    user_lang = (locale.getlocale()[0] or 'en_US')[:2]
except Exception:
    user_lang = 'en'

# Store in session state
if 'user_lang' not in st.session_state:
    st.session_state.user_lang = user_lang

# Translations for UI
translations = {
    'en': {
        'title': 'Quran Study Platform',
        'welcome': 'Welcome to the Quran Study Platform',
        'description': 'A comprehensive platform for Quran study with AI-powered features',
        'features': 'Features',
        'llm': 'LLM Text Generation',
        'qa': 'Q&A System',
        'tadabur': 'Tadabur (Definitions)',
        'tartil': 'Tartil (Search)',
        'tajwid': 'Tajwid (Numerical)',
        'translations': 'Translations'
    },
    'ar': {
        'title': 'منصة دراسة القرآن',
        'welcome': 'مرحبا بكم في منصة دراسة القرآن',
        'description': 'منصة شاملة لدراسة القرآن مع ميزات مدعومة بالذكاء الاصطناعي',
        'features': 'الميزات',
        'llm': 'توليد النصوص بالذكاء الاصطناعي',
        'qa': 'نظام الأسئلة والأجوبة',
        'tadabur': 'التدبر (التعريفات)',
        'tartil': 'الترتيل (البحث)',
        'tajwid': 'التجويد (التحليل العددي)',
        'translations': 'الترجمات'
    },
    'fr': {
        'title': 'Plateforme d\'étude du Coran',
        'welcome': 'Bienvenue sur la plateforme d\'étude du Coran',
        'description': 'Une plateforme complète pour l\'étude du Coran avec des fonctionnalités alimentées par l\'IA',
        'features': 'Fonctionnalités',
        'llm': 'Génération de texte IA',
        'qa': 'Système Q&R',
        'tadabur': 'Tadabur (Définitions)',
        'tartil': 'Tartil (Recherche)',
        'tajwid': 'Tajwid (Numérique)',
        'translations': 'Traductions'
    }
}

# Get translations for current language
t = translations.get(st.session_state.user_lang, translations['en'])

# Main page
st.title(f"☪️ {t['title']}")
st.write(f"**{t['welcome']}**")
st.write(t['description'])

st.markdown("---")

st.header(t['features'])

col1, col2, col3 = st.columns(3)

with col1:
    st.subheader("🤖 " + t['llm'])
    st.write("Generate Quranic text using trained GPT-2 and Llama models")
    
    st.subheader("❓ " + t['qa'])
    st.write("Browse questions and contribute answers with community moderation")

with col2:
    st.subheader("📖 " + t['tadabur'])
    st.write("Word-by-word definitions in multiple languages")
    
    st.subheader("🔍 " + t['tartil'])
    st.write("Search and find all occurrences of words and phrases")

with col3:
    st.subheader("🔢 " + t['tajwid'])
    st.write("Numerical analysis of Arabic letters (Abjad)")
    
    st.subheader("🌍 " + t['translations'])
    st.write("Browse and contribute translations")

st.markdown("---")
st.info("👈 Use the sidebar to navigate between features")
