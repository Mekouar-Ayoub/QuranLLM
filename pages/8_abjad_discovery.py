import streamlit as st
import sys
import os
import json
import unicodedata

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from services.abjad_engine import (
    run_pipeline,
    ABJAD_MAPPING,
    suggest_words,
    theosophical_reduction,
)

st.set_page_config(page_title="Abjad Discovery", page_icon="🔮", layout="wide")

# ═══════════════════════════════════════════════════════════════════════════
# PROFESSIONAL CSS
# ═══════════════════════════════════════════════════════════════════════════
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Amiri+Quran:wght@400;700&family=Amiri:ital@0;1&family=Inter:wght@300;400;500;600;700&display=swap');

    .main-header {
        background: linear-gradient(135deg, #0d3b0f 0%, #1a5c2a 40%, #2d7a3e 100%);
        padding: 28px 24px 20px;
        border-radius: 16px;
        margin-bottom: 20px;
        border: 1px solid rgba(255,255,255,0.08);
        box-shadow: 0 8px 32px rgba(0,0,0,0.15);
    }
    .main-header h1 {
        font-family: 'Amiri Quran', serif;
        color: #f5e6a3;
        font-size: 30px;
        margin: 0 0 4px 0;
        text-align: center;
        letter-spacing: 1px;
    }
    .main-header p {
        color: #c8e6c9;
        font-size: 14px;
        text-align: center;
        margin: 0;
        font-family: 'Inter', sans-serif;
    }

    /* ── Step indicators ── */
    .step-container {
        display: flex;
        align-items: center;
        justify-content: center;
        gap: 0;
        margin: 16px 0 24px;
    }
    .step-box {
        display: flex;
        align-items: center;
        gap: 6px;
        padding: 8px 16px;
        border-radius: 50px;
        font-family: 'Inter', sans-serif;
        font-size: 12px;
        font-weight: 600;
        color: #fff;
    }
    .step-1 { background: linear-gradient(135deg, #667eea, #764ba2); }
    .step-2 { background: linear-gradient(135deg, #f093fb, #f5576c); }
    .step-3 { background: linear-gradient(135deg, #4facfe, #00f2fe); }
    .step-num {
        width: 24px; height: 24px;
        border-radius: 50%;
        background: rgba(255,255,255,0.25);
        display: flex; align-items: center; justify-content: center;
        font-size: 12px; font-weight: 700;
    }
    .step-arrow { color: rgba(255,255,255,0.4); font-size: 16px; margin: 0 4px; }

    /* ── Section headers ── */
    .section-header {
        display: flex;
        align-items: center;
        gap: 10px;
        padding: 12px 16px;
        border-radius: 12px;
        margin-bottom: 14px;
    }
    .section-header .icon-badge {
        width: 36px; height: 36px;
        border-radius: 10px;
        display: flex; align-items: center; justify-content: center;
        font-size: 18px;
        flex-shrink: 0;
    }
    .section-header h2 {
        font-family: 'Amiri', serif;
        font-size: 18px;
        margin: 0;
        color: #1a237e;
    }
    .section-header p {
        font-family: 'Inter', sans-serif;
        font-size: 12px;
        color: #666;
        margin: 2px 0 0 0;
    }
    .sec-alchemy { background: linear-gradient(135deg, #ede7f6, #d1c4e9); border-left: 4px solid #764ba2; }
    .sec-detective { background: linear-gradient(135deg, #e8f5e9, #c8e6c9); border-left: 4px solid #2e7d32; }
    .sec-judge { background: linear-gradient(135deg, #e3f2fd, #bbdefb); border-left: 4px solid #1565c0; }
    .sec-export { background: linear-gradient(135deg, #fff3e0, #ffe0b2); border-left: 4px solid #ef6c00; }

    /* ── Letter cards ── */
    .letter-card {
        background: linear-gradient(145deg, #ffffff, #f8f9fa);
        border: 1px solid #e8e8e8;
        border-radius: 14px;
        padding: 16px 10px;
        text-align: center;
        transition: all 0.3s ease;
        box-shadow: 0 2px 8px rgba(0,0,0,0.04);
        position: relative;
        overflow: hidden;
    }
    .letter-card::before {
        content: '';
        position: absolute;
        top: 0; left: 0; right: 0;
        height: 4px;
        background: linear-gradient(90deg, #667eea, #764ba2);
        opacity: 0;
        transition: opacity 0.3s;
    }
    .letter-card:hover {
        transform: translateY(-3px);
        box-shadow: 0 10px 30px rgba(102,126,234,0.15);
        border-color: #667eea;
    }
    .letter-card:hover::before { opacity: 1; }
    .letter-card .arabic-char {
        font-family: 'Amiri Quran', serif;
        font-size: 44px;
        display: block;
        margin-bottom: 6px;
        color: #1a237e;
    }
    .letter-card .abjad-val {
        font-family: 'Inter', sans-serif;
        font-size: 26px;
        font-weight: 700;
        background: linear-gradient(135deg, #667eea, #764ba2);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        display: block;
    }
    .letter-card .abjad-name {
        font-family: 'Inter', sans-serif;
        font-size: 11px;
        color: #888;
        margin-top: 3px;
    }
    .letter-card .meaning-preview {
        font-family: 'Inter', sans-serif;
        font-size: 11px;
        color: #666;
        margin-top: 5px;
        line-height: 1.4;
    }

    /* ── Metrics ── */
    .metric-card {
        background: linear-gradient(145deg, #ffffff, #f0f4f8);
        border: 1px solid #e0e8f0;
        border-radius: 14px;
        padding: 16px;
        text-align: center;
        box-shadow: 0 2px 12px rgba(0,0,0,0.03);
    }
    .metric-card .metric-icon { font-size: 24px; margin-bottom: 4px; }
    .metric-card .metric-value {
        font-family: 'Amiri Quran', serif;
        font-size: 32px;
        font-weight: 700;
        color: #1a237e;
        display: block;
    }
    .metric-card .metric-label {
        font-family: 'Inter', sans-serif;
        font-size: 11px;
        color: #888;
        margin-top: 3px;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }

    /* ── Verse cards ── */
    .verse-card {
        background: #fafbfc;
        border: 1px solid #e8ecf0;
        border-radius: 12px;
        padding: 14px 18px;
        margin-bottom: 10px;
        transition: all 0.2s;
    }
    .verse-card:hover { border-color: #667eea; background: #f5f6ff; }
    .verse-loc {
        font-family: 'Inter', sans-serif;
        font-size: 11px;
        font-weight: 600;
        color: #667eea;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }
    .verse-arabic {
        font-family: 'Amiri Quran', serif;
        font-size: 19px;
        line-height: 2.4;
        text-align: right;
        direction: rtl;
        color: #1a1a2e;
        padding: 8px 0;
    }
    .verse-trans {
        font-size: 13px;
        color: #555;
        font-style: italic;
        line-height: 1.6;
    }
    .verse-score {
        display: inline-block;
        background: linear-gradient(135deg, #667eea, #764ba2);
        color: #fff;
        padding: 2px 10px;
        border-radius: 20px;
        font-size: 11px;
        font-weight: 600;
        font-family: 'Inter', sans-serif;
    }

    /* ── Badge ── */
    .badge {
        display: inline-block;
        padding: 2px 10px;
        border-radius: 20px;
        font-size: 10px;
        font-weight: 600;
        font-family: 'Inter', sans-serif;
    }
    .badge-green { background: #e8f5e9; color: #2e7d32; }
    .badge-blue { background: #e3f2fd; color: #1565c0; }
    .badge-gold { background: #fff8e1; color: #f57f17; }

    /* ── Input section ── */
    .input-section {
        background: linear-gradient(145deg, #ffffff, #f8f9ff);
        border: 2px solid #e0e8f0;
        border-radius: 14px;
        padding: 20px;
        margin-bottom: 20px;
        transition: border-color 0.3s;
    }
    .input-section:focus-within {
        border-color: #667eea;
        box-shadow: 0 0 0 3px rgba(102,126,234,0.1);
    }

    /* ── Divider ── */
    .gold-divider {
        height: 2px;
        background: linear-gradient(90deg, transparent, #f5e6a3, transparent);
        margin: 20px 0;
    }

    /* ── Streamlit overrides ── */
    .block-container { padding-top: 1rem; padding-bottom: 1rem; }
    div[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #f8f9ff 0%, #eef1f8 100%);
    }

    /* ── Tabs ── */
    .stTabs [data-baseweb="tab-list"] { gap: 4px; }
    .stTabs [data-baseweb="tab"] {
        border-radius: 10px 10px 0 0;
        font-family: 'Inter', sans-serif;
        font-size: 12px;
        font-weight: 600;
        padding: 8px 16px;
    }

    /* ── Responsive ── */
    @media (max-width: 768px) {
        .main-header h1 { font-size: 22px; }
        .step-container { flex-wrap: wrap; justify-content: center; }
        .letter-card .arabic-char { font-size: 32px; }
        .metric-card .metric-value { font-size: 24px; }
    }
</style>
""", unsafe_allow_html=True)

# ═══════════════════════════════════════════════════════════════════════════
# CONSTANTS & HELPERS
# ═══════════════════════════════════════════════════════════════════════════
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

if "abjad_input" not in st.session_state:
    st.session_state["abjad_input"] = ""
if "history" not in st.session_state:
    st.session_state["history"] = []
if "pipeline_cache" not in st.session_state:
    st.session_state["pipeline_cache"] = {}

def load_quran():
    with open(os.path.join(BASE_DIR, 'data', 'quran.json'), 'r', encoding='utf-8') as f:
        return json.load(f)

QURAN = load_quran()

@st.cache_data
def load_translations_en():
    path = os.path.join(BASE_DIR, "data", "quran_en.json")
    if not os.path.exists(path): return {}
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    return {
        (s["id"], v["id"]): v.get("translation", "")
        for s in data for v in s.get("verses", [])
    }

TRANSLATIONS_EN = load_translations_en()

def ignored_chars(word: str) -> list:
    return [c for c in word if not unicodedata.combining(c) and not c.isspace() and c not in ABJAD_MAPPING]


def build_export_markdown(result, total, reduction) -> str:
    ri = result.get("root_info", {})
    freq = result.get("frequency", {}).get("count", 0)
    L = [f"# 🔮 Analyse Abjad + Qorum : {result['word']}", "",
         f"- **Total Abjad** : {total}",
         f"- **Réduction théosophique** : {reduction}",
         f"- **Occurrences** : {freq}", ""]
    L.append("## 🧪 Signature Sémantique")
    for s in result["signature"]:
        L.append(f"- `{s['letter']}` (v.{s['abjad']}) → {s['meaning_fr']}")
    L += ["", "## 🔎 Racine"]
    if ri.get("found"):
        L.append(f"- **{ri['root']}** — {ri.get('meaning', '')} ({ri.get('frequency', 0)}x)")
    else:
        L.append("- Aucune racine trouvée.")
    L += ["", "## 📜 Canal Lexical"]
    for v in result.get("rag_lexical", []):
        L.append(f"**{v['surah']}:{v['verse']}** — {v.get('arabic_text', '')}")
    L += ["", "## 🧠 Canal Sémantique"]
    for v in result.get("rag_semantic", []):
        L.append(f"**{v['surah']}:{v['verse']}** (score {v.get('score', 0):.2f})")
    return "\n".join(L)


# ═══════════════════════════════════════════════════════════════
# SIDEBAR (minimal — only settings & history)
# ═══════════════════════════════════════════════════════════════════════════
with st.sidebar:
    st.markdown('<div class="sidebar-title" style="color:#1a237e;font-size:16px;font-weight:700;margin-bottom:12px;padding-bottom:8px;border-bottom:2px solid #667eea;">⚙️ Paramètres</div>', unsafe_allow_html=True)
    threshold = st.slider("Seuil sémantique", 0.0, 1.0, 0.3, 0.05,
                          help="Score de similarité minimum pour le canal sémantique.")

    if st.session_state["history"]:
        def _select_history():
            st.session_state["abjad_input"] = st.session_state["history_select"]
        st.selectbox("Historique", st.session_state["history"],
                     key="history_select", on_change=_select_history)

# ═══════════════════════════════════════════════════════════════════════════
# HEADER
# ═══════════════════════════════════════════════════════════════════════════
st.markdown("""
<div class="main-header">
    <h1>🔮 Abjad Discovery</h1>
    <p>Analysez un mot arabe — lettres, valeurs Abjad, signification Qorum, et correspondances coraniques</p>
</div>
""", unsafe_allow_html=True)

st.markdown("""
<div class="step-container">
    <div class="step-box step-1"><span class="step-num">1</span> L'Alchimiste</div>
    <span class="step-arrow">→</span>
    <div class="step-box step-2"><span class="step-num">2</span> Le Détective</div>
    <span class="step-arrow">→</span>
    <div class="step-box step-3"><span class="step-num">3</span> Le Juge</div>
</div>
""", unsafe_allow_html=True)

# ═══════════════════════════════════════════════════════════════════════════
# INPUT
# ═══════════════════════════════════════════════════════════════════════════
st.markdown("""
<div class="input-section">
    <label style="font-family:'Inter',sans-serif;font-size:14px;font-weight:600;color:#333;">🔤 Entrez un mot arabe</label>
</div>
""", unsafe_allow_html=True)

word = st.text_input("", key="abjad_input",
                     placeholder="مثال: الأنبياء، الله، رحمن، علم",
                     label_visibility="collapsed")

if word:
    norm_word = word.strip()
    bad = ignored_chars(norm_word)
    if bad:
        st.warning(f"Caractères non arabes ignorés : {' '.join(bad)}")

    # ── Pipeline ─────────────────────────────────────────────
    cache = st.session_state["pipeline_cache"]
    cache_key = (norm_word, threshold)
    if len(cache) > 20:
        st.session_state["pipeline_cache"] = {}
        cache = st.session_state["pipeline_cache"]
    if cache_key not in cache:
        with st.spinner("🔬 Analyse en cours..."):
            cache[cache_key] = run_pipeline(norm_word, threshold=threshold)
    result = cache[cache_key]

    if norm_word not in st.session_state["history"]:
        st.session_state["history"].insert(0, norm_word)
        st.session_state["history"] = st.session_state["history"][:12]

    # ═════════════════════════════════════════════════════════
    # METRICS BAR
    # ═════════════════════════════════════════════════════════
    total_abjad = sum(s["abjad"] for s in result["signature"])
    reduction = theosophical_reduction(total_abjad) if result["signature"] else 0
    freq = result.get("frequency", {}).get("count", 0)
    root_info = result.get("root_info", {})
    extracted_root = result.get("extracted_root")

    col1, col2, col3, col4 = st.columns(4)
    m1, m2, m3, m4 = [st.empty() for _ in range(4)]

    with col1:
        m1.markdown(f"""<div class="metric-card"><div class="metric-icon">📊</div>
            <span class="metric-value">{total_abjad}</span>
            <span class="metric-label">Total Abjad</span></div>""", unsafe_allow_html=True)
    with col2:
        m2.markdown(f"""<div class="metric-card"><div class="metric-icon">📖</div>
            <span class="metric-value">{freq}</span>
            <span class="metric-label">Occurrences</span></div>""", unsafe_allow_html=True)
    with col3:
        m3.markdown(f"""<div class="metric-card"><div class="metric-icon">🧮</div>
            <span class="metric-value">{reduction}</span>
            <span class="metric-label">Réduction</span></div>""", unsafe_allow_html=True)
    with col4:
        root_text = root_info.get("root", extracted_root or "—")
        m4.markdown(f"""<div class="metric-card"><div class="metric-icon">🔤</div>
            <span class="metric-value" style="font-size:16px;">{root_text}</span>
            <span class="metric-label">Racine</span></div>""", unsafe_allow_html=True)

    # ═════════════════════════════════════════════════════════
    # STEP 1: L'ALCHIMISTE
    # ═════════════════════════════════════════════════════════
    st.markdown("""
    <div class="section-header sec-alchemy">
        <div class="icon-badge" style="background:#764ba2;">🧪</div>
        <div><h2>L'Alchimiste</h2><p>Décomposition en lettres + valeurs Abjad + sens Qorum</p></div>
    </div>
    """, unsafe_allow_html=True)

    if result["signature"]:
        n_sig = len(result["signature"])
        cols = st.columns(n_sig)
        for i, s in enumerate(result["signature"]):
            with cols[i]:
                st.markdown(
                    f"<div class='letter-card'>"
                    f"<span class='arabic-char'>{s['letter']}</span>"
                    f"<span class='abjad-val'>{s['abjad']}</span>"
                    f"<span class='abjad-name'>{s.get('name','')}</span>"
                    f"<div class='meaning-preview'>{s['meaning_fr']}</div>"
                    f"</div>",
                    unsafe_allow_html=True,
                )
    else:
        st.warning("Aucune lettre reconnue dans ce mot.")

    # ═════════════════════════════════════════════════════════
    # STEP 2: LE DÉTECTIVE
    # ═════════════════════════════════════════════════════════
    st.markdown('<div class="gold-divider"></div>', unsafe_allow_html=True)
    st.markdown("""
    <div class="section-header sec-detective">
        <div class="icon-badge" style="background:#2e7d32;">🔎</div>
        <div><h2>Le Détective</h2><p>Recherche de la racine et correspondances dans le corpus</p></div>
    </div>
    """, unsafe_allow_html=True)

    col_root_info, col_meta = st.columns([2, 1])
    with col_root_info:
        if root_info.get("found"):
            st.markdown(
                f"""<div style="background:linear-gradient(135deg,#e8f5e9,#c8e6c9);border-radius:10px;padding:14px;border-left:4px solid #2e7d32;margin-bottom:10px;">
                <span style="font-family:'Amiri',serif;font-size:20px;font-weight:700;color:#1b5e20;">📚 Racine : <code>{root_info['root']}</code></span>
                <p style="font-family:'Inter',sans-serif;font-size:13px;color:#333;margin:6px 0 0 0;"><strong>Sens :</strong> {root_info['meaning']}</p>
                </div>""",
                unsafe_allow_html=True,
            )
        elif extracted_root:
            st.markdown(
                f"""<div style="background:linear-gradient(135deg,#fff8e1,#ffe0b2);border-radius:10px;padding:14px;border-left:4px solid #ef6c00;margin-bottom:10px;">
                <span style="font-family:'Amiri',serif;font-size:20px;font-weight:700;color:#e65100;">🔤 Racine extraite : <code>{extracted_root}</code></span>
                <p style="font-family:'Inter',sans-serif;font-size:13px;color:#333;margin:6px 0 0 0;">Devinée par heuristique</p>
                </div>""",
                unsafe_allow_html=True,
            )
            sugg = suggest_words(norm_word, limit=8)
            if sugg:
                st.markdown("**✨ Suggestions :**")
                s_cols = st.columns(min(4, len(sugg)))
                for i, sg in enumerate(sugg):
                    with s_cols[i % 4]:
                        if st.button(sg["word"], key=f"sugg_{norm_word}_{i}"):
                            st.session_state["abjad_input"] = sg["word"]
                            st.rerun()
        else:
            st.info("Aucune racine trouvée.")

    with col_meta:
        if root_info.get("found"):
            freq2 = root_info.get("frequency", 0)
            if freq2 > 0:
                st.markdown(
                    f'<div class="metric-card" style="margin-bottom:8px;"><span class="metric-value" style="font-size:22px;">{freq2}</span><span class="metric-label">Occurrences cumulées</span></div>',
                    unsafe_allow_html=True,
                )
        if same_root := root_info.get("root_words", []):
            with st.expander(f"📚 Mots de même racine ({len(same_root)})", expanded=False):
                for rw in same_root[:20]:
                    st.markdown(f"- {rw}")

    # ── Double canal RAG ──
    st.markdown('<div class="gold-divider"></div>', unsafe_allow_html=True)
    tab_lexical, tab_semantic = st.tabs(["📜 Canal Lexical", "🧠 Canal Sémantique"])

    lexical = result.get("rag_lexical", [])
    semantic = result.get("rag_semantic", [])
    root_label = extracted_root or root_info.get("root", "?")

    def _render_verse(v, is_semantic):
        with st.container():
            loc = f"{v['surah']}:{v['verse']}"
            arabic = v.get('arabic_text', '')
            col1, col2 = st.columns([1, 3]) if is_semantic else st.columns([1, 4])
            with col1:
                badge = "badge-blue" if is_semantic else "badge-green"
                st.markdown(f'<span class="verse-loc">{loc}</span> <span class="badge {badge}">{v.get("match_type","lexical")}</span>', unsafe_allow_html=True)
                if is_semantic and 'score' in v:
                    st.markdown(f'<span class="verse-score">Score: {v["score"]:.2f}</span>', unsafe_allow_html=True)
            with col2:
                if arabic:
                    st.markdown(f"<div class='verse-arabic'>{arabic}</div>", unsafe_allow_html=True)
                trans = v.get('translation', '')
                if trans:
                    st.markdown(f'<div class="verse-trans">🌍 {trans[:150]}...</div>', unsafe_allow_html=True)
                    with st.expander("Traduction complète", expanded=False):
                        st.write(trans)
                st.markdown("---")

    with tab_lexical:
        if lexical:
            st.caption(f"{len(lexical)} versets trouvés contenant la racine `{root_label}`")
            for v in lexical:
                _render_verse(v, is_semantic=False)
        else:
            st.info("Aucun verset trouvé avec cette racine.")

    with tab_semantic:
        if semantic:
            st.caption(f"{len(semantic)} versets sémantiques (seuil : {threshold:.2f})")
            for v in semantic:
                _render_verse(v, is_semantic=True)
        else:
            st.info("Aucun verset complémentaire par similarité sémantique.")

    # ── Prompt display ──
    st.markdown("""
    <div style="background:#1a237e; color:#fff; border-radius:12px; padding:16px; margin-bottom:12px;">
    <span style="font-family:'Inter',sans-serif; font-weight:600; font-size:14px;">⚖️ Prompt</span>
    <p style="font-family:'Inter',sans-serif; font-size:12px; color:#c8e6c9; margin:4px 0 0 0;">Copiez-le ou utilisez-le avec un LLM externe</p>
    </div>
    """, unsafe_allow_html=True)
    st.markdown(f"```\n{result['prompt']}\n```", unsafe_allow_html=True)

        # ── Synthèse IA via Groq ──
    st.markdown("""
    <div class="section-header sec-judge">
        <div class="icon-badge" style="background:#1565c0;">🧠</div>
        <div><h2>Synthèse IA</h2><p>Appel automatique à Groq LLM</p></div>
    </div>
    """, unsafe_allow_html=True)

    with st.spinner("🧠 Groq analyse la signature Abjad..."):
        try:
            from groq import Groq
            client = Groq(api_key=os.environ.get("GROQ_API_KEY"))
            response = client.chat.completions.create(
                model="openai/gpt-oss-20b",
                messages=[
                    {"role": "user", "content": result["prompt"]}
                ],
                temperature=0.4,
            )
            answer = response.choices[0].message.content
            st.markdown(
                f'<div style="background:#f0f4f8;border-radius:12px;'
                f'padding:18px;border-left:4px solid #4caf50;'
                f'margin-top:12px;font-size:15px;line-height:1.8;'
                f'text-align:justify;">{answer}</div>',
                unsafe_allow_html=True,
            )
            llm_txt = f"# Synthèse IA — {norm_word}\n\n{answer}"
            st.download_button("⬇️ Télécharger (MD)", llm_txt,
                               file_name=f"synthèse_{norm_word}.md",
                               mime="text/markdown",
                               use_container_width=True)
        except Exception as e:
            st.error(f"Erreur Groq : {e}")

    # ═════════════════════════════════════════════════════════
    # EXPORT
    # ═════════════════════════════════════════════════════════
