import json
import os
import unicodedata

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# ── Shared cache ──────────────────────────────────────────────────────────────
_QURAN = None
_TRANSLATIONS = None


def _load_quran():
    global _QURAN
    if _QURAN is None:
        path = os.path.join(BASE_DIR, "data", "quran.json")
        with open(path, "r", encoding="utf-8") as f:
            _QURAN = json.load(f)
    return _QURAN


def _load_translations():
    global _TRANSLATIONS
    if _TRANSLATIONS is None:
        path = os.path.join(BASE_DIR, "data", "quran_en.json")
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        lookup = {}
        for surah in data:
            for verse in surah.get("verses", []):
                lookup[(surah["id"], verse["id"])] = verse.get("translation", "")
        _TRANSLATIONS = lookup
    return _TRANSLATIONS


def _strip_tashkeel(text: str) -> str:
    normalized = unicodedata.normalize('NFKD', text)
    return ''.join(c for c in normalized if not unicodedata.combining(c))


def _normalize(text: str) -> str:
    w = _strip_tashkeel(text)
    w = w.replace('أ', 'ا').replace('إ', 'ا').replace('آ', 'ا')
    w = w.replace('ة', 'ه')
    w = w.replace('ى', 'ي')
    w = w.replace('ٰ', 'ا').replace('ٱ', 'ا')
    w = w.replace('ؤ', 'و').replace('ئ', 'ي')
    return w.strip()


def search_lexical_in_quran(root: str, limit: int = 10) -> list:
    """
    Cherche les versets du Coran contenant la racine (ou le mot) donnée.
    Compare le texte normalisé de chaque verset avec la racine normalisée.

    Retourne une liste de dicts contenant :
      - surah (int), verse (int)
      - arabic_text (str), translation (str)
      - match_type (str) = "lexical"
    """
    quran = _load_quran()
    translations = _load_translations()
    root_norm = _normalize(root)

    if not root_norm:
        return []

    results = []
    for surah in quran:
        for verse in surah.get("verses", []):
            verse_text = verse.get("text", "")
            verse_norm = _normalize(verse_text)

            if root_norm not in verse_norm:
                continue

            sk = (surah["id"], verse["id"])
            results.append({
                "surah": surah["id"],
                "verse": verse["id"],
                "arabic_text": verse_text,
                "translation": translations.get(sk, ""),
                "match_type": "lexical",
            })
            if len(results) >= limit:
                return results

    return results


def search_both_channels(word: str, root: str | None,
                         semantic_fn, limit: int = 5) -> dict:
    """
    Exécute les deux canaux de recherche et évite les doublons.

    Retourne :
      - lexical  : list de versets (contenant le mot/racine)
      - semantic : list de versets (similarité sémantique, sans doublons)
    """
    # Canal 1 : lexical
    lexical = search_lexical_in_quran(root, limit=limit) if root else []
    lexical_keys = {(v["surah"], v["verse"]) for v in lexical}

    # Canal 2 : sémantique (avec dédoublonnage)
    semantic_raw = semantic_fn() if callable(semantic_fn) else (semantic_fn or [])
    semantic = []
    for v in semantic_raw:
        key = (v.get("surah", 0), v.get("verse", 0))
        if key not in lexical_keys:
            v["match_type"] = v.get("match_type", "semantic")
            semantic.append(v)
        if len(semantic) >= limit:
            break

    return {
        "lexical": lexical,
        "semantic": semantic,
    }
