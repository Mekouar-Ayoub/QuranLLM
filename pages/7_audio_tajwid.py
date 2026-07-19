import streamlit as st
import sys
import os
import json
import io
import requests
import numpy as np
import torch
from transformers import Wav2Vec2ForCTC, Wav2Vec2Processor

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

st.set_page_config(page_title="Audio & Tajwid", page_icon="🎙️", layout="wide")

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_HEADERS = {'User-Agent': 'QuranLLM-Research/1.0 (educational project)', 'Referer': 'https://alquran.cloud/'}
MODEL_NAME = "aitor-alvarez/wav2vec2-xls-r-300m-ar"
TARGET_SR = 16000

# ------------------------------------------------------------------------------
# 1. LOAD DATA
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
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    lookup = {}
    for surah in data:
        for verse in surah.get("verses", []):
            lookup[(surah["id"], verse["id"])] = verse.get("translation", "")
    return lookup

@st.cache_data(ttl=86400)
def fetch_reciters():
    try:
        r = requests.get('https://api.alquran.cloud/v1/edition', headers=_HEADERS, timeout=15)
        data = r.json()
        editions = data.get('data', [])
        audio_editions = [e for e in editions if e.get('type') == 'versebyverse' and e.get('format') == 'audio']
        seen = {}
        for e in audio_editions:
            name = e.get('englishName', '')
            if name not in seen:
                seen[name] = e
        return sorted(seen.values(), key=lambda x: x.get('englishName', ''))
    except Exception:
        return []

quran = load_quran()
translations_en = load_translations_en()
reciters = fetch_reciters()

# ------------------------------------------------------------------------------
# 2. GLOBAL VERSE OFFSETS
# ------------------------------------------------------------------------------
surah_offsets = []
global_verse = 1
for s in quran:
    vc = len(s.get('verses', []))
    surah_offsets.append({'id': s['id'], 'start': global_verse, 'count': vc})
    global_verse += vc

# ------------------------------------------------------------------------------
# 3. FONT
# ------------------------------------------------------------------------------
st.markdown(
    '<link href="https://fonts.googleapis.com/css2?family=Amiri+Quran&family=Amiri:ital@0;1&display=swap" rel="stylesheet">',
    unsafe_allow_html=True,
)

# ------------------------------------------------------------------------------
# 4. MODEL LOADING
# ------------------------------------------------------------------------------
@st.cache_resource
def load_wav2vec2():
    try:
        processor = Wav2Vec2Processor.from_pretrained(MODEL_NAME)
        model = Wav2Vec2ForCTC.from_pretrained(MODEL_NAME)
        model.eval()
        return processor, model
    except Exception as e:
        return None, None

# ------------------------------------------------------------------------------
# 5. AUDIO PROCESSING
# ------------------------------------------------------------------------------
def load_audio_bytes_to_array(audio_bytes, label=""):
    import tempfile
    tmp_path = None
    try:
        tmp = tempfile.NamedTemporaryFile(suffix=".mp3", delete=False)
        tmp_path = tmp.name
        tmp.write(audio_bytes)
        tmp.close()
        import librosa
        audio_array, _ = librosa.load(tmp_path, sr=TARGET_SR)
        return audio_array
    except Exception as e:
        import sys
        print(f"[audio_load ERROR {label}]: {e}", file=sys.stderr)
        return None
    finally:
        if tmp_path is not None:
            try:
                os.unlink(tmp_path)
            except Exception:
                pass

def download_qari_audio(reciter_id, surah_id, verse_id, bitrate="64"):
    import sys
    try:
        r = requests.get(
            f'https://api.alquran.cloud/v1/surah/{surah_id}/{reciter_id}',
            headers=_HEADERS, timeout=15
        )
        r.raise_for_status()
        data = r.json()
        if data.get('code') != 200:
            print(f"[qari_api ERROR]: code={data.get('code')} msg={data.get('status')}", file=sys.stderr)
            return None
        verses = data.get('data', {}).get('ayahs', [])
        if not verses or verse_id < 1 or verse_id > len(verses):
            print(f"[qari_api ERROR]: no verses or bad verse_id {verse_id}/{len(verses)}", file=sys.stderr)
            return None
        cdn_url = verses[verse_id - 1].get('audio', '')
        secondary = verses[verse_id - 1].get('audioSecondary', [])
        for u in secondary:
            if f'/{bitrate}/' in u:
                cdn_url = u
                break
        if not cdn_url:
            print(f"[qari_api ERROR]: empty CDN URL", file=sys.stderr)
            return None
        print(f"[qari_api] fetching: {cdn_url}", file=sys.stderr)
        r2 = requests.get(cdn_url, headers=_HEADERS, timeout=30)
        r2.raise_for_status()
        print(f"[qari_api] got {len(r2.content)} bytes, type={r2.headers.get('Content-Type')}", file=sys.stderr)
        return r2.content
    except Exception as e:
        print(f"[qari_api EXCEPTION]: {e}", file=sys.stderr)
        return None

def extract_ctc_segments(audio_array, processor, model):
    if processor is None or model is None:
        return None, ""
    try:
        inputs = processor(audio_array, sampling_rate=TARGET_SR, return_tensors="pt", padding=True)
        with torch.no_grad():
            logits = model(**inputs).logits[0]

        input_len = inputs.input_values.shape[1]
        num_frames = logits.shape[0]
        frame_duration = (input_len / TARGET_SR) / num_frames

        path = torch.argmax(logits, dim=-1).tolist()
        blank_id = processor.tokenizer.pad_token_id or 0

        segments = []
        i = 0
        while i < len(path):
            token_id = path[i]
            if token_id != blank_id:
                start = i
                while i < len(path) and path[i] == token_id:
                    i += 1
                end = i - 1
                char = processor.tokenizer.decode([token_id])
                segments.append({
                    'char': char,
                    'start_frame': start,
                    'end_frame': end,
                    'duration': (end - start + 1) * frame_duration,
                })
            else:
                i += 1

        recognized = ''.join(s['char'] for s in segments)
        return segments, recognized
    except Exception:
        return None, ""

def compare_segments(user_seg, qari_seg):
    comparisons = []
    min_len = min(len(user_seg), len(qari_seg))
    for i in range(min_len):
        u, q = user_seg[i], qari_seg[i]
        if q['duration'] > 0:
            ratio = u['duration'] / q['duration']
        else:
            ratio = 1.0
        is_error = ratio > 1.5 or ratio < 0.67
        comparisons.append({
            'char': u['char'],
            'user_duration': u['duration'],
            'qari_duration': q['duration'],
            'ratio': ratio,
            'is_error': is_error,
        })
    return comparisons

# ------------------------------------------------------------------------------
# 6. UI
# ------------------------------------------------------------------------------
st.title("🎙️ Analyse Audio & Tajwid")
st.markdown(
    "Récitez un verset et comparez votre récitation à celle d'un **Qari** professionnel. "
    "L'IA analyse la durée de chaque lettre pour détecter les erreurs de **Madd (allongement)**."
)
st.markdown("---")

# ---- CONTROLS ----
col1, col2 = st.columns([2, 1.5])

with col1:
    surah_options = [f"{s['id']:>3}. {s['name']} ({s.get('transliteration', '')})" for s in quran]
    sel_surah = st.selectbox("📖 Sourate", surah_options, key="audio_surah")
    surah_idx = surah_options.index(sel_surah)
    surah = quran[surah_idx]
    surah_id = surah['id']
    verses = surah.get('verses', [])

    verse_options = [f"Verset {v['id']}" for v in verses]
    sel_verse = st.selectbox("🔖 Verset", verse_options, key="audio_verse")
    verse_id = int(sel_verse.split()[-1])
    verse_text = verses[verse_id - 1]['text']

with col2:
    if reciters:
        reciter_opts = {f"{r['englishName']} ({r.get('name', '')})": i for i, r in enumerate(reciters)}
        sel_rec = st.selectbox("🎤 Récitateur de référence", list(reciter_opts.keys()), key="audio_reciter")
        reciter_id = reciters[reciter_opts[sel_rec]]['identifier']
    else:
        reciter_id = None
        st.warning("Aucun récitateur disponible.")

# ---- VERSE DISPLAY ----
st.markdown(
    f"<div style='font-family:\"Amiri Quran\",\"Amiri\",serif; font-size:28px; "
    f"text-align:center; padding:20px; background:#f9f5e7; border-radius:10px; "
    f"line-height:2.2; direction:rtl;'>{verse_text}</div>",
    unsafe_allow_html=True,
)
vkey = (surah_id, verse_id)
if vkey in translations_en:
    st.markdown(
        f"<div style='text-align:center; font-size:14px; color:#555; padding:8px;'>"
        f"<em>{translations_en[vkey]}</em></div>",
        unsafe_allow_html=True,
    )

st.markdown("---")

# ---- AUDIO INPUT ----
st.markdown("### 🎤 Enregistrez ou téléchargez votre récitation")

try:
    from audio_recorder_streamlit import audio_recorder
    has_recorder = True
except ImportError:
    has_recorder = False

user_audio_bytes = None

if has_recorder:
    rec_col, rec_info = st.columns([1, 3])
    with rec_col:
        audio_data = audio_recorder(
            text="🎙️ Enregistrer",
            recording_color="#e74c3c",
            neutral_color="#6c757d",
            icon_name="microphone",
            key="quran_recorder",
        )
    with rec_info:
        st.caption("Cliquez pour commencer l'enregistrement, recliquez pour arrêter.")
    if audio_data is not None and len(audio_data) > 0:
        user_audio_bytes = audio_data
else:
    st.info("💡 Installez `audio-recorder-streamlit` pour l'enregistrement direct depuis le navigateur.")

uploaded = st.file_uploader("📁 Ou téléchargez un fichier audio (WAV/MP3)", type=['wav', 'mp3', 'm4a', 'ogg'], key="audio_upload")
if uploaded is not None:
    user_audio_bytes = uploaded.getvalue()

if user_audio_bytes:
    st.audio(user_audio_bytes, format="audio/wav")

# ---- ANALYSIS ----
st.markdown("---")
btn_col, info_col = st.columns([1, 3])
with btn_col:
    analyze = st.button("🔍 Analyser", use_container_width=True, type="primary", disabled=user_audio_bytes is None)
with info_col:
    if user_audio_bytes is None:
        st.info("🎙️ Enregistrez ou importez votre récitation pour lancer l'analyse.")

if analyze and user_audio_bytes and reciter_id:
    status_box = st.empty()
    status_box.info("🔄 Chargement du modèle de reconnaissance vocale...")

    processor, model = load_wav2vec2()
    if processor is None:
        st.error("⚠️ Le modèle Wav2Vec2 n'a pas pu être chargé. Vérifiez votre connexion Internet.")
        st.stop()

    status_box.info("🔄 Traitement de votre audio...")
    user_array = load_audio_bytes_to_array(user_audio_bytes, "user")
    if user_array is None:
        st.error("⚠️ Impossible de lire votre fichier audio. Utilisez un fichier WAV ou MP3 valide.")
        st.stop()

    status_box.info(f"🔄 Téléchargement de l'audio du Qari (sourate {surah_id}, verset {verse_id})...")
    qari_mp3 = download_qari_audio(reciter_id, surah_id, verse_id)
    if qari_mp3 is None:
        st.error("⚠️ Impossible de télécharger l'audio du Qari.")
        st.stop()

    qari_array = load_audio_bytes_to_array(qari_mp3, "qari")
    if qari_array is None:
        st.error("⚠️ Impossible de traiter l'audio du Qari.")
        st.stop()

    status_box.info("🔄 Extraction des segments phonétiques (forced alignment)...")
    user_seg, user_text = extract_ctc_segments(user_array, processor, model)
    qari_seg, qari_text = extract_ctc_segments(qari_array, processor, model)

    if not user_seg or not qari_seg:
        st.error("⚠️ L'extraction phonétique a échoué. Essayez un enregistrement plus clair.")
        st.stop()

    comparisons = compare_segments(user_seg, qari_seg)
    if not comparisons:
        st.warning("⚠️ Aucune correspondance trouvée entre les deux récitations.")
        st.stop()

    status_box.empty()

    # ---- RESULTS ----
    st.markdown("---")
    st.markdown("### 📊 Résultats de l'analyse")

    error_count = sum(1 for c in comparisons if c['is_error'])
    total = len(comparisons)
    accuracy = ((total - error_count) / total) * 100 if total > 0 else 0

    m1, m2, m3 = st.columns(3)
    m1.metric("📝 Lettres analysées", total)
    m2.metric("✅ Correctes", total - error_count)
    m3.metric("⚠️ Erreurs de Madd", error_count)

    bar_color = "#4caf50" if accuracy >= 80 else "#ff9800" if accuracy >= 50 else "#f44336"
    st.markdown(
        f"<div style='background:#eee; border-radius:10px; height:24px; position:relative;'>"
        f"<div style='background:{bar_color}; width:{accuracy}%; height:24px; border-radius:10px; "
        f"text-align:center; color:white; font-size:13px; line-height:24px;'>{accuracy:.0f}%</div></div>",
        unsafe_allow_html=True,
    )

    # ---- HIGHLIGHTED VERSE DISPLAY ----
    st.markdown("#### 🔦 Analyse lettre par lettre")
    st.markdown(
        "<style>"
        ".tw-green { background:#c8e6c9; padding:2px 5px; border-radius:4px; display:inline-block; margin:1px 0; }"
        ".tw-red { background:#ffcdd2; padding:2px 5px; border-radius:4px; border-bottom:3px solid #c62828; display:inline-block; margin:1px 0; }"
        "</style>",
        unsafe_allow_html=True,
    )

    parts = [
        "<div style='font-family:\"Amiri Quran\",\"Amiri\",serif; font-size:30px; "
        "text-align:center; padding:20px; background:#f9f5e7; border-radius:10px; "
        "line-height:2.5; direction:rtl;'>"
    ]
    for c in comparisons:
        char = c['char']
        if c['is_error']:
            if c['ratio'] > 1.5:
                tip = f"⚠️ Madd trop long: {c['user_duration']*1000:.0f}ms (Qari: {c['qari_duration']*1000:.0f}ms)"
            elif c['ratio'] < 0.67:
                tip = f"⚠️ Madd trop court: {c['user_duration']*1000:.0f}ms (Qari: {c['qari_duration']*1000:.0f}ms)"
            else:
                tip = f"⚠️ Durée anormale: {c['user_duration']*1000:.0f}ms vs {c['qari_duration']*1000:.0f}ms"
            parts.append(f"<span class='tw-red' title='{tip}'>{char}</span>")
        else:
            parts.append(
                f"<span class='tw-green' title='✓ {c['user_duration']*1000:.0f}ms (Qari: {c['qari_duration']*1000:.0f}ms)'>{char}</span>"
            )
    parts.append("</div>")
    st.markdown("".join(parts), unsafe_allow_html=True)

    st.caption(
        "🟢 Vert = durée conforme au Qari &nbsp;|&nbsp; 🔴 Rouge = erreur de Madd "
        "(survolez les lettres pour voir les durées détaillées)"
    )

    # ---- AUDIO PLAYERS ----
    st.markdown("### ▶️ Écoute comparative")
    ap1, ap2 = st.columns(2)
    with ap1:
        st.markdown("**Votre récitation**")
        st.audio(user_audio_bytes, format="audio/wav")
    with ap2:
        st.markdown(f"**{sel_rec}** — récitation de référence")
        st.audio(qari_mp3, format="audio/mpeg")

    # ---- DETAILED TABLE ----
    with st.expander("📋 Détail des durées par lettre"):
        tbl = []
        for c in comparisons:
            tbl.append({
                "Lettre": c['char'],
                "Vous (ms)": f"{c['user_duration']*1000:.0f}",
                "Qari (ms)": f"{c['qari_duration']*1000:.0f}",
                "Ratio": f"{c['ratio']:.2f}",
                "": "⚠️" if c['is_error'] else "✅",
            })
        if tbl:
            st.table(tbl)

    # ---- TAJWID RULES REFERENCE ----
    with st.expander("📖 Règles de Madd — Rappel"):
        st.markdown("""
        | Type de Madd | Nombre de temps (harakat) | Exemple |
        |---|---|---|
        | **Madd Asli** (naturel) | 2 temps | قال، يقول |
        | **Madd Wajib Muttasil** | 4-5 temps | جاء، شيء |
        | **Madd Jaiz Munfasil** | 4-5 temps | في أنفسكم |
        | **Madd Lazim** | 6 temps (obligatoire) | الحاقة، آلآن |
        | **Madd 'Aridh Lil-Sukoon** | 2-4-6 temps | العالمين |
        """)

    st.success("✅ Analyse terminée ! Entraînez-vous sur les lettres signalées en rouge.")

st.markdown("---")
st.caption("⚙️ Modèle : Wav2Vec2-XLS-R-300M (Arabic) | Traitement local via PyTorch | Aucune donnée envoyée à un serveur externe")
