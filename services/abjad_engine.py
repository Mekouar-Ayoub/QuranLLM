import json
import os
import sys
import unicodedata

import numpy as np
from sklearn.metrics.pairwise import cosine_similarity
from sentence_transformers import SentenceTransformer

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from database import ABJAD_MAPPING
from services.root_extractor import extract_root_arabic
from services.rag_retriever import search_both_channels, search_lexical_in_quran

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# ── Load Qorum Table ──────────────────────────────────────────────────────────
def load_qorum():
    path = os.path.join(BASE_DIR, "data", "qorum_table.json")
    if not os.path.exists(path):
        return {}
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)

QORUM = load_qorum()

# ── Load Word-Root Map (enriched) ─────────────────────────────────────────────
def load_word_root_map():
    path = os.path.join(BASE_DIR, "data", "word_root_map.json")
    if not os.path.exists(path):
        return {"words": {}, "roots": {}, "frequency": {}}
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)

WORD_ROOT_DATA = load_word_root_map()

# Also keep the original root_meanings.json for backward compatibility
def load_roots():
    path = os.path.join(BASE_DIR, "data", "root_meanings.json")
    if not os.path.exists(path):
        return {}
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)

ROOTS = load_roots()

# ── Load Quran ────────────────────────────────────────────────────────────────
def load_quran():
    path = os.path.join(BASE_DIR, "data", "quran.json")
    if not os.path.exists(path):
        return []
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)

QURAN = load_quran()

def load_translations():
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

TRANSLATIONS = load_translations()

# ── Load Arabic verse text (from quran.json Uthmani script) ───────────────────
def load_arabic_text():
    path = os.path.join(BASE_DIR, "data", "quran.json")
    if not os.path.exists(path):
        return {}
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    lookup = {}
    for surah in data:
        for verse in surah.get("verses", []):
            lookup[(surah["id"], verse["id"])] = verse.get("text", "")
    return lookup

ARABIC_TEXT = load_arabic_text()

# ── Embedder (lazy) ───────────────────────────────────────────────────────────
_embedder = None

def get_embedder():
    global _embedder
    if _embedder is None:
        _embedder = SentenceTransformer("paraphrase-multilingual-MiniLM-L12-v2")
    return _embedder


# ══════════════════════════════════════════════════════════════════════════════
# ÉTAPE 1: L'ALCHIMISTE — Signature Sémantique
# ══════════════════════════════════════════════════════════════════════════════

def get_letter_signature(word: str):
    results = []
    for char in word:
        if char in QORUM:
            info = QORUM[char]
            results.append({
                "letter": char,
                "abjad": info["abjad"],
                "meaning_fr": info["meaning_fr"],
                "meaning_en": info["meaning_en"],
            })
        elif char in ABJAD_MAPPING:
            results.append({
                "letter": char,
                "abjad": ABJAD_MAPPING[char],
                "meaning_fr": "(valeur connue, sens Qorum non trouvé)",
                "meaning_en": "(value known, Qorum meaning not found)",
            })
    return results


def format_signature_text(signature: list):
    parts = []
    for s in signature:
        parts.append(f"'{s['letter']}' (v.{s['abjad']}) → {s['meaning_fr']}")
    return "\n".join(parts)


# ══════════════════════════════════════════════════════════════════════════════
# ÉTAPE 2: LE DÉTECTIVE — RAG
# ══════════════════════════════════════════════════════════════════════════════

def strip_tashkeel(text: str) -> str:
    normalized = unicodedata.normalize('NFKD', text)
    return ''.join(c for c in normalized if not unicodedata.combining(c))


def normalize_arabic(word: str) -> str:
    w = strip_tashkeel(word)
    w = w.replace('أ', 'ا').replace('إ', 'ا').replace('آ', 'ا')
    w = w.replace('ة', 'ه')
    w = w.replace('ى', 'ي')
    w = w.replace('ٰ', 'ا').replace('ٱ', 'ا')
    return w.strip()


def extract_root_candidates(word: str) -> list:
    """Generate candidate root forms using iterative stripping (tadabur-style)."""
    cleaned = normalize_arabic(word)
    candidates = [cleaned]

    # 1) Strip definite article
    for p in ['ال', 'أل', 'إل']:
        if cleaned.startswith(p):
            stem = cleaned[len(p):]
            candidates.append(stem)

            # 1b) If stem starts with alif (broken plural pattern أفعل/أفعال/أفعلاء)
            if stem.startswith('ا'):
                candidates.append(stem[1:])
            break

    # 2) Strip single-letter verb prefixes
    base = candidates[-1] if len(candidates) > 1 else cleaned
    for p in ['ن', 'ي', 'ت', 'أ', 'س', 'ب', 'ف', 'ل']:
        if base.startswith(p) and len(base) > 3:
            candidates.append(base[len(p):])
            break

    # 3) Strip common suffixes iteratively
    suffixes = ['هم', 'كم', 'نا', 'ها', 'كما', 'كن', 'تن', 'تم',
                'تا', 'وا', 'ني', 'ه', 'ي', 'ك', 'ة', 'ات',
                'ون', 'ين', 'ان', 'اء', 'ون']
    base2 = candidates[-1]
    for s in suffixes:
        if base2.endswith(s) and len(base2) - len(s) >= 2:
            candidates.append(base2[:-len(s)])
            break

    return list(dict.fromkeys(candidates))  # preserve order, deduplicate


def search_roots(word: str):
    """Find root info + related words + frequency using the enriched word_root_map."""
    norm = normalize_arabic(word)
    candidates = extract_root_candidates(word)

    # ── Look up the word in the enriched map ───────────────────────────────────
    word_map = WORD_ROOT_DATA.get("words", {})
    root_dict = WORD_ROOT_DATA.get("roots", {})
    freq_dict = WORD_ROOT_DATA.get("frequency", {})

    root_info = None
    for cand in candidates:
        if cand in word_map:
            root_info = word_map[cand]
            break

    if root_info is None:
        return {
            "found": False,
            "root": None,
            "meaning": None,
            "root_words": [],
            "frequency": 0,
            "details": [],
        }

    root_clean = root_info["root"].replace(" ", "")

    # ── All words sharing this root ──────────────────────────────────────────
    same_root_words = root_dict.get(root_clean, [])

    # ── Frequency ────────────────────────────────────────────────────────────
    word_freq = sum(
        freq_dict.get(w, {}).get("count", 0)
        for w in same_root_words
        if w != norm
    )
    word_freq += freq_dict.get(norm, {}).get("count", 0)

    # Format details for display
    details = [{
        "word": norm,
        "root": root_info["root"],
        "meaning": root_info.get("meaning", ""),
    }]

    return {
        "found": True,
        "root": root_info["root"],
        "meaning": root_info.get("meaning", ""),
        "root_words": same_root_words[:20],
        "frequency": word_freq,
        "details": details,
    }


def compute_word_frequency(word: str) -> dict:
    """Return word frequency in the Quran corpus."""
    norm = normalize_arabic(word)
    freq_dict = WORD_ROOT_DATA.get("frequency", {})
    entry = freq_dict.get(norm, {})
    return {
        "word": norm,
        "count": entry.get("count", 0),
        "forms": entry.get("forms", []),
    }


def format_root_section(root_info: dict, word: str) -> str:
    """Format the root section for the prompt."""
    if not root_info["found"]:
        return f"Aucune racine trouvée pour '{word}'."

    lines = [
        f"Racine : {root_info['root']}",
        f"Sens racine : {root_info['meaning']}",
    ]

    # Frequency
    freq = root_info.get("frequency", 0)
    if freq > 0:
        lines.append(f"Fréquence cumulée dans le Coran : {freq} occurrences")

    # Related words
    same_root = root_info.get("root_words", [])
    if same_root:
        n = min(len(same_root), 12)
        lines.append(f"Mots coraniques de la même racine ({n}) :")
        for rw in same_root[:n]:
            rw_info = WORD_ROOT_DATA.get("words", {}).get(rw, {})
            rw_meaning = rw_info.get("meaning", "") if rw_info else ""
            rw_freq = WORD_ROOT_DATA.get("frequency", {}).get(rw, {}).get("count", 0)
            lines.append(f"  - {rw} ({rw_freq}x) → {rw_meaning[:60]}")

    return "\n".join(lines)


# ── Verse semantic cache ──────────────────────────────────────────────────────
_verse_cache = None
_EMBED_CACHE_PATH = os.path.join(BASE_DIR, "data", "verse_embeddings.npy")


def suggest_words(prefix: str, limit: int = 8) -> list:
    """Suggest known Quranic words starting with the (normalized) prefix."""
    norm_prefix = normalize_arabic(prefix)
    if len(norm_prefix) < 2:
        return []
    words = WORD_ROOT_DATA.get("words", {})
    suggestions = []
    for w, info in words.items():
        if w.startswith(norm_prefix):
            suggestions.append({
                "word": w,
                "root": info.get("root", ""),
                "meaning": info.get("meaning", ""),
            })
            if len(suggestions) >= limit:
                break
    return suggestions


def theosophical_reduction(n: int) -> int:
    """Réduit un nombre à un chiffre (somme itérative des chiffres)."""
    while n > 9:
        n = sum(int(d) for d in str(n))
    return n


def build_verse_cache():
    global _verse_cache
    if _verse_cache is not None:
        return

    texts = []
    keys = []
    for surah in QURAN:
        for verse in surah.get("verses", []):
            vkey = (surah["id"], verse["id"])
            trans = TRANSLATIONS.get(vkey, "")
            t = verse.get("text", "")
            texts.append(f"{trans} {t}")
            keys.append(vkey)

    if os.path.exists(_EMBED_CACHE_PATH):
        try:
            embs = np.load(_EMBED_CACHE_PATH)
            if embs.ndim == 2 and embs.shape[0] == len(texts):
                _verse_cache = {"embeddings": embs, "items": list(zip(keys, texts))}
                return
        except Exception:
            pass

    embedder = get_embedder()
    embs = embedder.encode(texts, show_progress_bar=False)
    try:
        np.save(_EMBED_CACHE_PATH, np.asarray(embs))
    except Exception as e:
        import sys as _sys
        print(f"[abjad] cache save failed: {e}", file=_sys.stderr)
    _verse_cache = {"embeddings": embs, "items": list(zip(keys, texts))}


def search_verses_by_semantic(signature: list, top_k=5, threshold=0.3):
    meanings_text = " ".join(s["meaning_en"] for s in signature).strip()
    arabic_chars = "".join(s["letter"] for s in signature)
    query_text = f"{meanings_text} {arabic_chars}".strip()
    if not query_text:
        return []

    embedder = get_embedder()
    query_emb = embedder.encode([query_text])
    build_verse_cache()

    all_embs = np.array(_verse_cache["embeddings"])
    scores = cosine_similarity(query_emb, all_embs)[0]
    top_idx = scores.argsort()[-top_k:][::-1]

    results = []
    for i in top_idx:
        if scores[i] >= threshold:
            sk, st = _verse_cache["items"][i]
            results.append({
                "surah": sk[0],
                "verse": sk[1],
                "text": st,
                "score": float(scores[i]),
                "translation": TRANSLATIONS.get(sk, ""),
                "arabic_text": ARABIC_TEXT.get(sk, ""),
            })
    return results


# ══════════════════════════════════════════════════════════════════════════════
# ÉTAPE 3: LE JUGE — Prompt
# ══════════════════════════════════════════════════════════════════════════════

def build_abjad_signature_text(signature: list) -> str:
    """Format letter signature as a markdown table."""
    lines = ["| Lettre | Valeur Abjad | Sens Qorum |", "|--------|-------------|------------|"]
    for s in signature:
        lines.append(f"| {s['letter']} | {s['abjad']} | {s['meaning_fr'][:60]} |")
    total = sum(s["abjad"] for s in signature)
    lines.append(f"\n**Total Abjad : {total}**")
    return "\n".join(lines)


def build_prompt(word: str, signature: list, root_info: dict, verses: list):
    sig_text = build_abjad_signature_text(signature)
    root_text = format_root_section(root_info, word)
    freq_info = compute_word_frequency(word)

    verse_text = "Aucun verset trouvé."
    if verses:
        lines = []
        for v in verses[:5]:
            loc = f"Sourate {v['surah']}, Verset {v['verse']}"
            arabic = v.get('arabic_text', '')
            trans = v.get('translation', '')
            mtype = v.get('match_type', 'semantic')
            score_str = f" (score: {v['score']:.2f})" if 'score' in v else ""
            lines.append(f"- **{loc}** [{mtype}]{score_str}")
            if arabic:
                lines.append(f"  Texte : {arabic}")
            if trans:
                lines.append(f"  Traduction : {trans}")
        verse_text = "\n".join(lines)

    prompt = f"""Tu es un exégète spécialisé dans l'analyse des mots du Coran, combinant la science du symbolisme des lettres (Ilm ul Huroof / Abjad) avec l'étude contextuelle (Tafsir).

## Mot à analyser
« {word} »
Fréquence dans le Coran : {freq_info.get('count', 0)} occurrence(s)

## ① Décomposition Abjad + Qorum
{sig_text}

## ② Analyse étymologique
{root_text}

## ③ Versets contextuellement pertinents
{verse_text}

## Consigne
En croisant les trois dimensions ci-dessus :
1. La valeur symbolique de chaque lettre (Qorum)
2. La racine et les mots apparentés dans le Coran
3. Le contexte réel des versets où ce mot ou ses dérivés apparaissent

Produis une analyse structurée en 4 parties :
- **Décomposition lettre par lettre** : relie chaque valeur Abjad au sens Qorum
- **Synthèse symbolique** : que raconte la combinaison des lettres ?
- **Contexte coranique** : comment le mot est-il utilisé dans les versets ?
- **Définition finale** : définition précise et sourcée de ce mot

Sois précis, cite les numéros de sourates/versets, et explique ton raisonnement."""
    return prompt


def run_pipeline(word: str, threshold: float = 0.3):
    signature = get_letter_signature(word)
    root_info = search_roots(word)
    freq_info = compute_word_frequency(word)

    # ── Two-channel RAG ──────────────────────────────────────────────────────
    extracted_root = extract_root_arabic(word)
    full_semantic = search_verses_by_semantic(signature, threshold=threshold)

    def _semantic_fn():
        return full_semantic

    channels = search_both_channels(
        word=word,
        root=extracted_root or root_info.get("root"),
        semantic_fn=_semantic_fn,
        limit=5,
    )

    # Build prompt avec les deux canaux
    prompt = build_prompt(
        word=word,
        signature=signature,
        root_info=root_info,
        verses=channels["lexical"] + channels["semantic"],
    )

    return {
        "word": word,
        "signature": signature,
        "root_info": root_info,
        "frequency": freq_info,
        "rag_lexical": channels["lexical"],
        "rag_semantic": channels["semantic"],
        "extracted_root": extracted_root,
        "verses": channels["lexical"] + channels["semantic"],
        "prompt": prompt,
    }
