import streamlit as st
import sys
import os
import json
import requests

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

st.set_page_config(page_title="Récitation Audio", page_icon="🎧", layout="wide")

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_HEADERS = {'User-Agent': 'QuranLLM-Research/1.0 (educational project)'}

# ------------------------------------------------------------------------------
# 1. LOAD LOCAL DATA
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

quran = load_quran()
translations_en = load_translations_en()

# ------------------------------------------------------------------------------
# 2. COMPUTE GLOBAL VERSE OFFSETS
# ------------------------------------------------------------------------------
surah_offsets = []
global_verse = 1
for s in quran:
    vc = len(s.get('verses', []))
    surah_offsets.append({
        'id': s['id'],
        'name': s['name'],
        'transliteration': s.get('transliteration', ''),
        'revelationType': s.get('revelationType', ''),
        'start': global_verse,
        'count': vc
    })
    global_verse += vc

TOTAL_VERSES = global_verse - 1

# ------------------------------------------------------------------------------
# 3. FETCH RECITERS
# ------------------------------------------------------------------------------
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

reciters = fetch_reciters()
if not reciters:
    st.warning("Impossible de charger la liste des récitateurs.")
    st.stop()

# ------------------------------------------------------------------------------
# 4. SESSION STATE
# ------------------------------------------------------------------------------
if 'surah_index' not in st.session_state:
    st.session_state.surah_index = 0
if 'reciter_index' not in st.session_state:
    st.session_state.reciter_index = 0
if 'bitrate' not in st.session_state:
    st.session_state.bitrate = '64'
if 'continuous' not in st.session_state:
    st.session_state.continuous = True

# ------------------------------------------------------------------------------
# FONT
# ------------------------------------------------------------------------------
st.markdown(
    '<link href="https://fonts.googleapis.com/css2?family=Amiri+Quran&family=Amiri:ital@0;1&display=swap" rel="stylesheet">',
    unsafe_allow_html=True,
)

# ------------------------------------------------------------------------------
# 5. CONTROLS
# ------------------------------------------------------------------------------
st.title("🎧 Récitation Audio du Coran")
st.markdown("Lecture verset par verset en continu")
st.markdown("---")

c1, c2, c3, c4 = st.columns([2, 1.2, 1, 1])

with c1:
    reciter_options = {f"{r['englishName']} ({r.get('name', '')})": i
                       for i, r in enumerate(reciters)}
    sel_reciter = st.selectbox("Récitateur", list(reciter_options.keys()),
                               index=min(st.session_state.reciter_index, len(reciter_options)-1))
    st.session_state.reciter_index = reciter_options[sel_reciter]
    reciter_id = reciters[st.session_state.reciter_index]['identifier']
    reciter_name = reciters[st.session_state.reciter_index]['englishName']

with c2:
    st.session_state.bitrate = "64" if "64" in st.selectbox(
        "Qualité", ["64 kbps", "128 kbps"],
        index=0 if st.session_state.bitrate == '64' else 1
    ) else "128"

with c3:
    st.session_state.continuous = st.toggle("Continu", value=st.session_state.continuous)

with c4:
    st.markdown("<br>", unsafe_allow_html=True)
    if st.button("⟳ Recharger", use_container_width=True):
        st.rerun()

# ------------------------------------------------------------------------------
# 6. SURAH NAVIGATION
# ------------------------------------------------------------------------------
st.markdown("---")
surah_options = [f"{s['id']:>3}. {s['name']} ({s.get('transliteration', '')})"
                 for s in quran]
sel_surah = st.selectbox("Choisir une sourate", surah_options,
                         index=st.session_state.surah_index)
st.session_state.surah_index = surah_options.index(sel_surah)

nav1, nav2, nav3, nav4, nav5 = st.columns([1, 1, 3, 1, 1])

with nav1:
    if st.button("⏮ Précédente", use_container_width=True,
                 disabled=(st.session_state.surah_index == 0)):
        st.session_state.surah_index -= 1
        st.rerun()
with nav2:
    if st.button("⏭ Suivante", use_container_width=True,
                 disabled=(st.session_state.surah_index >= len(quran) - 1)):
        st.session_state.surah_index += 1
        st.rerun()

surah = quran[st.session_state.surah_index]
surah_id = surah['id']
verses = surah.get('verses', [])
so = surah_offsets[st.session_state.surah_index]

with nav3:
    st.markdown(
        f"<div style='text-align:center; padding:6px; font-size:17px;'>"
        f"<strong>Sourate {surah_id} : {surah['name']}</strong> "
        f"({surah.get('transliteration', '')})</div>",
        unsafe_allow_html=True,
    )
with nav4:
    st.metric("Versets", so['count'])
with nav5:
    st.metric("Type", so['revelationType'])

# ------------------------------------------------------------------------------
# 7. BUILD VERSE-BY-VERSE PLAYLIST (offsets only)
# ------------------------------------------------------------------------------
# Pass surah offsets and current index to JS. The JS constructs audio URLs.
offsets_json = json.dumps(surah_offsets, ensure_ascii=False)
current_surah_idx = st.session_state.surah_index
continuous_val = "true" if st.session_state.continuous else "false"

# ------------------------------------------------------------------------------
# 8. CLIENT-SIDE VERSE-BY-VERSE AUDIO PLAYER
# ------------------------------------------------------------------------------
st.markdown("---")
st.markdown("### ▶️ Lecteur verset par verset")

player_html = f"""
<div id="quran-player" style="text-align:center; padding:6px 0;">
  <div id="player-info" style="font-size:17px; font-weight:600; margin-bottom:6px;"></div>
  <div id="verse-info" style="font-size:14px; color:#555; margin-bottom:8px;"></div>
  <div style="display:flex; justify-content:center; align-items:center; gap:10px; margin-bottom:6px;">
    <button id="prev-btn" style="font-size:16px; padding:4px 14px; border:1px solid #999; border-radius:5px; background:#f0f0f0; cursor:pointer;">⏮</button>
    <button id="play-btn" style="font-size:16px; padding:4px 22px; border:1px solid #1565c0; border-radius:5px; background:#bbdefb; cursor:pointer; font-weight:bold;">▶</button>
    <button id="next-btn" style="font-size:16px; padding:4px 14px; border:1px solid #999; border-radius:5px; background:#f0f0f0; cursor:pointer;">⏭</button>
  </div>
  <audio id="audio-player" controls style="width:70%; min-width:280px;" preload="auto"></audio>
  <div id="progress-text" style="font-size:12px; color:#888; margin-top:4px;"></div>
</div>

<script>
(function() {{
  var surahOffsets = {offsets_json};
  var surahIdx = {current_surah_idx};
  var verseIdx = 0;
  var continuous = {continuous_val};
  var reciterId = '{reciter_id}';
  var bitrate = '{st.session_state.bitrate}';
  var reciterName = '{reciter_name}';

  if (!surahOffsets.length) return;

  var audio = document.getElementById('audio-player');
  var info = document.getElementById('player-info');
  var verseInfo = document.getElementById('verse-info');
  var progress = document.getElementById('progress-text');
  var playBtn = document.getElementById('play-btn');
  var prevBtn = document.getElementById('prev-btn');
  var nextBtn = document.getElementById('next-btn');

  function getGlobalVerse(sIdx, vIdx) {{
    return surahOffsets[sIdx].start + vIdx;
  }}

  function getAudioUrl(globalV) {{
    return 'https://cdn.islamic.network/quran/audio/' + bitrate + '/' + reciterId + '/' + globalV + '.mp3';
  }}

  function updateInfo() {{
    var so = surahOffsets[surahIdx];
    var globalV = getGlobalVerse(surahIdx, verseIdx);
    info.innerHTML = '🎙 ' + so.name + ' (' + so.transliteration + ')';
    verseInfo.innerHTML = 'Verset ' + (verseIdx+1) + '/' + so.count;
    progress.textContent = 'Sourate ' + so.id + ' | Verset ' + (verseIdx+1) + ' | Global #' + globalV;
  }}

  function loadVerse(sIdx, vIdx) {{
    surahIdx = sIdx;
    verseIdx = vIdx;
    var globalV = getGlobalVerse(surahIdx, verseIdx);
    audio.src = getAudioUrl(globalV);
    audio.load();
    updateInfo();
  }}

  function doPlay() {{
    var p = audio.play();
    if (p !== undefined) {{
      p.then(function() {{
        playBtn.textContent = '⏸';
      }}).catch(function(e) {{
        if (e.name !== 'AbortError') playBtn.textContent = '▶';
      }});
    }}
  }}

  function doPause() {{
    audio.pause();
    playBtn.textContent = '▶';
  }}

  function togglePlay() {{
    audio.paused ? doPlay() : doPause();
  }}

  function nextVerse() {{
    var so = surahOffsets[surahIdx];
    if (verseIdx + 1 < so.count) {{
      // Next verse in same surah
      loadVerse(surahIdx, verseIdx + 1);
      doPlay();
    }} else if (continuous && surahIdx + 1 < surahOffsets.length) {{
      // Next surah, first verse
      loadVerse(surahIdx + 1, 0);
      doPlay();
    }} else {{
      // End of Quran
      doPause();
    }}
  }}

  function prevVerse() {{
    if (verseIdx > 0) {{
      loadVerse(surahIdx, verseIdx - 1);
      doPlay();
    }} else if (surahIdx > 0) {{
      var prev = surahOffsets[surahIdx - 1];
      loadVerse(surahIdx - 1, prev.count - 1);
      doPlay();
    }}
  }}

  // Auto-advance on verse end
  audio.addEventListener('ended', function() {{
    nextVerse();
  }});

  // Error: try next verse
  audio.addEventListener('error', function() {{
    if (continuous) nextVerse();
  }});

  // Manual controls
  playBtn.addEventListener('click', togglePlay);
  nextBtn.addEventListener('click', nextVerse);
  prevBtn.addEventListener('click', prevVerse);

  // Keyboard
  document.addEventListener('keydown', function(e) {{
    var t = e.target.tagName;
    if (t === 'INPUT' || t === 'TEXTAREA' || t === 'SELECT') return;
    if (e.code === 'Space') {{ e.preventDefault(); togglePlay(); }}
    if (e.code === 'ArrowRight') {{ e.preventDefault(); nextVerse(); }}
    if (e.code === 'ArrowLeft') {{ e.preventDefault(); prevVerse(); }}
  }});

  // Start: wait for audio to be ready, then try to auto-play
  loadVerse(surahIdx, verseIdx);
  progress.textContent = 'Chargement...';

  function tryPlay() {{
    var p = audio.play();
    if (p !== undefined) {{
      p.then(function() {{
        playBtn.textContent = '⏸';
        progress.textContent = '';
      }}).catch(function() {{
        playBtn.textContent = '▶';
        progress.textContent = '🔇 Cliquez sur ▶ pour démarrer';
      }});
    }}
  }}

  audio.addEventListener('canplaythrough', function onReady() {{
    audio.removeEventListener('canplaythrough', onReady);
    tryPlay();
  }});

  if (audio.readyState >= 3) {{
    tryPlay();
  }}
}})();
</script>
"""

st.components.v1.html(player_html, height=160)

# ------------------------------------------------------------------------------
# 9. VERSES OF CURRENT SURAH (highlighted by JS via CSS)
# ------------------------------------------------------------------------------
st.markdown("---")
st.markdown(f"### 📖 Sourate {surah_id} : {surah['name']} — Tous les versets")

for i, v in enumerate(verses):
    v_key = (surah_id, i + 1)
    v_tr = translations_en.get(v_key, '')

    st.markdown(
        f"<div class='quran-verse' id='verse-{i+1}' "
        f"style='font-family:\"Amiri Quran\",\"Amiri\",serif; "
        f"font-size:20px; padding:10px 14px; "
        f"background:{'#f9f5e7' if i % 2 == 0 else '#fff'}; "
        f"border-radius:6px; line-height:2.2; text-align:right;"
        f"border-right:3px solid {'#c9a96e' if i % 2 == 0 else '#ddd'};'>"
        f"<span style='font-size:14px; color:#888;'>{i+1}.</span> {v['text']}"
        f"</div>",
        unsafe_allow_html=True,
    )
    if v_tr:
        st.markdown(
            f"<div style='font-size:14px; color:#555; padding:4px 14px 10px 14px; "
            f"background:#f0f4f8; border-radius:0 0 6px 6px; "
            f"border-left:3px solid #4caf50; margin-bottom:6px;'>"
            f"<em>{v_tr}</em></div>",
            unsafe_allow_html=True,
        )

# ------------------------------------------------------------------------------
# FOOTER
# ------------------------------------------------------------------------------
st.markdown("---")
st.caption(
    f"🔊 {len(reciters)} récitateurs • "
    f"Verset par verset • {TOTAL_VERSES} versets au total • "
    f"Espace: play/pause • ← →: préc/suiv"
)
