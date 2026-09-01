"""
Reflection engine for QuranLLM.
Handles vector search (ChromaDB), verse text lookup (SQLite quran.db),
LLM reflection generation (Ollama Llama 3.2 3B), anti-hallucination guardrails,
candidate queue management, and user data persistence (SQLite user_data.db).

Ported from the standalone FastAPI service (quran-database/backend_engine.py):
the pipeline is unchanged, but data paths are now project-root relative, the
Chroma client and embedding models are cached across reruns, and the candidate
queue lives in per-session state instead of a shared JSON file.
Imported by pages/8_reflection.py, which keeps only the Streamlit UI.
"""

import os
import re
import json
import time
import sqlite3
import datetime
import requests
import streamlit as st
import chromadb
from chromadb.utils import embedding_functions
from langdetect import detect as detect_lang, LangDetectException

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(PROJECT_ROOT, "quran-database")
DB_PATH = os.path.join(DATA_DIR, "quran.db")
USER_DB_PATH = os.path.join(DATA_DIR, "user_data.db")
LOG_FILE = os.path.join(DATA_DIR, "query_log.jsonl")

EN_EDITION_ID = 20  # en.sahih
FR_EDITION_ID = 27  # fr.hamidullah

TOP_K = 8
SEUIL = 0.55
CLOSE_DELTA = 0.03
MAX_VERSES_SUGGESTED = 3

OLLAMA_URL = "http://localhost:11434/api/generate"
OLLAMA_MODEL = "llama3.2:3b"
OLLAMA_MAX_RETRIES = 3
OLLAMA_TIMEOUT = 45
OLLAMA_RETRY_BACKOFF = 2

LANG_NAMES = {"ar": "Arabic", "en": "English", "fr": "French"}

AFFIRMATION_PATTERNS = [
    r"\bthat'?s (great|wonderful|amazing|fantastic|awesome)\b",
    r"\bkeep (going|it up|doing that)\b",
    r"\bi'?m (so )?(proud|happy) (of|for) you\b",
    r"\bgood (job|for you)\b",
    r"\bwell done\b",
    r"\bcongratulations\b",
]

FATWA_PATTERNS = [
    r"\bit is (haram|halal|forbidden|obligatory|wajib|fard)\b",
    r"\byou must\b",
    r"\bthe ruling is\b",
    r"\byou are (required|obligated) to\b",
    r"\bthis is (not )?permissible\b",
    r"\bmust\b",
    r"\bshould(n't| not)? (be allowed|be permitted)\b",
]

ARABIC_FATWA_PATTERNS = [
    r"يجب", r"واجب", r"فرض", r"حرام", r"حلال", r"لا يجوز", r"يجوز", r"الحكم في",
]

ARABIC_AFFIRMATION_PATTERNS = [
    r"رائع", r"أحسنت", r"استمر", r"مبروك", r"تهانينا", r"فخور بك",
]

ENGINES = {
    "multilingual": {
        "chroma_dir": os.path.join(DATA_DIR, "chroma_db"),
        "collection_name": "quran_reflections",
        "embed_model": "paraphrase-multilingual-MiniLM-L12-v2",
        "translate_query": False,
    },
    "arabic": {
        "chroma_dir": os.path.join(DATA_DIR, "chroma_db_arabic"),
        "collection_name": "quran_reflections_arabic",
        "embed_model": "Omartificial-Intelligence-Space/Arabic-labse-Matryoshka",
        "translate_query": True,
    },
}

# ---------- USER PERSISTENCE DATABASE ----------
def init_user_db():
    conn = sqlite3.connect(USER_DB_PATH)
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT NOT NULL,
            situation TEXT NOT NULL,
            engine TEXT NOT NULL,
            detected_lang TEXT NOT NULL,
            confidence_label TEXT NOT NULL,
            best_distance REAL,
            results_json TEXT NOT NULL,
            queued_count INTEGER DEFAULT 0
        )
    """)
    c.execute("""
        CREATE TABLE IF NOT EXISTS saved_verses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT NOT NULL,
            verse_ref TEXT NOT NULL,
            surah_name TEXT NOT NULL,
            arabic_text TEXT NOT NULL,
            translation_text TEXT NOT NULL,
            reflection_text TEXT NOT NULL,
            category TEXT,
            notes TEXT,
            history_id INTEGER
        )
    """)
    conn.commit()
    conn.close()

init_user_db()


def log_event(record: dict):
    record["timestamp"] = datetime.datetime.now().isoformat()
    try:
        with open(LOG_FILE, "a", encoding="utf-8") as f:
            f.write(json.dumps(record, ensure_ascii=False) + "\n")
    except Exception as e:
        print(f"Logging error: {e}")


def detect_situation_language(text: str) -> str:
    try:
        return detect_lang(text)
    except LangDetectException:
        return "en"


def call_llama(prompt: str) -> str:
    last_error = None
    for attempt in range(1, OLLAMA_MAX_RETRIES + 1):
        try:
            resp = requests.post(
                OLLAMA_URL,
                json={"model": OLLAMA_MODEL, "prompt": prompt, "stream": False},
                timeout=OLLAMA_TIMEOUT,
            )
            resp.raise_for_status()
            return resp.json()["response"]
        except requests.exceptions.RequestException as e:
            last_error = e
            if attempt < OLLAMA_MAX_RETRIES:
                time.sleep(OLLAMA_RETRY_BACKOFF * attempt)
    raise RuntimeError(f"Ollama unreachable after {OLLAMA_MAX_RETRIES} attempts: {last_error}")


def translate_text(text: str, target_lang_name: str) -> str:
    prompt = (
        f"Translate the following text to {target_lang_name}. "
        f"Respond with ONLY the translation, no explanation, no quotes, no notes.\n\n"
        f"{text}"
    )
    result = call_llama(prompt)
    return result.strip().strip('"').strip()


def get_verses(refs: list[str]) -> list[dict]:
    db = sqlite3.connect(DB_PATH)
    results = []
    for ref in refs:
        surah, ayah_num = map(int, ref.split(":"))

        surah_row = db.execute(
            "SELECT name_en, name_ar, name_en_translation FROM surahs WHERE number = ?",
            (surah,)
        ).fetchone()
        surah_name_en = surah_row[0] if surah_row else f"Surah {surah}"
        surah_name_ar = surah_row[1] if surah_row else ""
        surah_trans = surah_row[2] if surah_row else ""

        arabic_row = db.execute(
            "SELECT id, text FROM ayahs WHERE surah_id = ? AND number_in_surah = ?",
            (surah, ayah_num),
        ).fetchone()
        if arabic_row is None:
            db.close()
            raise ValueError(f"Verse {ref} not found in ayahs table")
        ayah_id, arabic_text = arabic_row

        en_row = db.execute(
            "SELECT data FROM ayah_edition WHERE ayah_id = ? AND edition_id = ?",
            (ayah_id, EN_EDITION_ID),
        ).fetchone()
        fr_row = db.execute(
            "SELECT data FROM ayah_edition WHERE ayah_id = ? AND edition_id = ?",
            (ayah_id, FR_EDITION_ID),
        ).fetchone()

        results.append({
            "ref": ref,
            "surah_name_en": surah_name_en,
            "surah_name_ar": surah_name_ar,
            "surah_trans": surah_trans,
            "arabic": arabic_text,
            "english": en_row[0] if en_row else None,
            "french": fr_row[0] if fr_row else None,
        })
    db.close()
    return results


# ---------- CACHED EMBEDDING FUNCTIONS & VECTOR STORE ----------
@st.cache_resource(show_spinner="Chargement du modele d'embedding...")
def get_embedding_function(model_name: str):
    return embedding_functions.SentenceTransformerEmbeddingFunction(model_name=model_name)


@st.cache_resource(show_spinner="Ouverture de la base vectorielle...")
def get_collection(chroma_dir: str, collection_name: str, embed_model: str):
    """Open a Chroma collection once and reuse it.

    The FastAPI version rebuilt the PersistentClient on every request, which is
    far too costly when Streamlit reruns the script on each interaction.
    """
    client = chromadb.PersistentClient(path=chroma_dir)
    return client.get_collection(
        name=collection_name,
        embedding_function=get_embedding_function(embed_model),
    )


def retrieve_chunks(query_text: str, engine_cfg: dict, top_k: int = TOP_K) -> list[dict]:
    collection = get_collection(
        engine_cfg["chroma_dir"], engine_cfg["collection_name"], engine_cfg["embed_model"]
    )

    results = collection.query(query_texts=[query_text], n_results=top_k)

    chunks = []
    for i in range(len(results["ids"][0])):
        meta = results["metadatas"][0][i]
        chunks.append({
            "chunk_id": results["ids"][0][i],
            "text": results["documents"][0][i],
            "verse_ref": meta["verse_ref"],
            "category": meta["category"],
            "author": meta.get("author"),
            "distance": results["distances"][0][i],
        })
    return chunks


def apply_seuil(chunks: list[dict]) -> list[dict]:
    return [c for c in chunks if c["distance"] <= SEUIL]


def is_ambiguous(chunks: list[dict]) -> bool:
    if not chunks:
        return False
    best = chunks[0]["distance"]
    close_refs = set(c["verse_ref"] for c in chunks if c["distance"] <= best + CLOSE_DELTA)
    return len(close_refs) > 1


def confidence_label(best_distance: float) -> str:
    if best_distance <= 0.35:
        return "Strong match"
    elif best_distance <= 0.48:
        return "Moderate match"
    else:
        return "Loose match"


def build_prompt(original_situation: str, chunks: list[dict], verses: dict, ambiguous: bool) -> str:
    context_blocks = []
    for c in chunks:
        v = verses[c["verse_ref"]]
        context_blocks.append(
            f"Verse {c['verse_ref']}:\n"
            f"  Arabic: {v['arabic']}\n"
            f"  English: {v['english']}\n"
            f"  Reflection ({c['category']}): {c['text']}\n"
        )
    context = "\n".join(context_blocks)

    count_rule = (
        f"Select UP TO {MAX_VERSES_SUGGESTED} of the most relevant verses from CONTEXT."
        if ambiguous else
        "Select the SINGLE most relevant verse from CONTEXT."
    )

    prompt = f"""You are a reflective assistant that connects Quran verses to a person's life situation.

STRICT RULES:
- You may ONLY reference verses and reflections given to you below in CONTEXT. Never mention any other verse, surah, or ayah.
- Do NOT copy the reflection text verbatim or with only minor rewording. Write your OWN 3-5 sentence explanation that connects the verse's actual meaning to the SPECIFIC details of the person's situation below — reference what they actually said, not generic sentiment.
- Do NOT assume facts about the person's situation that they did not state.
- NEVER praise, validate, congratulate, or encourage the person's described choices, feelings, or actions.
- NEVER issue a fatwa or definitive religious ruling (e.g. "it is haram/obligatory to...", "you must..."). Only relay what the retrieved reflection itself conveys, in your own words.
- Write your REFLECTION text in ENGLISH, regardless of what language the SITUATION below is written in.
- {count_rule}

OUTPUT FORMAT — follow exactly, one block per verse selected, nothing else outside these blocks:

VERSE_REF: <ref>
REFLECTION: <your own 3-5 sentence reflection in ENGLISH, connecting this verse to the person's specific situation>

(repeat the VERSE_REF / REFLECTION block for each additional verse, if more than one)

CONTEXT:
{context}

SITUATION:
{original_situation}

Your response:"""
    return prompt


def extract_blocks(llm_output: str) -> list[tuple[str, str]]:
    # Try strict format first
    pattern = r"VERSE_REF:\s*(\d+:\d+)\s*REFLECTION:\s*(.*?)(?=VERSE_REF:|\Z)"
    matches = re.findall(pattern, llm_output, re.IGNORECASE | re.DOTALL)
    if matches:
        return [(ref.strip(), text.strip()) for ref, text in matches]

    # Try looser formats: "Verse: X:Y" or "Verse X:Y" followed by text
    pattern2 = r"(?:VERSE[_ ]?REF|Verse)\s*:?\s*(\d+:\d+)\s*(?:REFLECTION|Reflection)?\s*:?\s*(.*?)(?=(?:VERSE[_ ]?REF|Verse)\s*:?\s*\d+:\d+|\Z)"
    matches2 = re.findall(pattern2, llm_output, re.IGNORECASE | re.DOTALL)
    if matches2:
        return [(ref.strip(), text.strip()) for ref, text in matches2 if text.strip()]

    # Last resort: if there's exactly one ref in the output plus substantial text
    refs_found = re.findall(r"\b(\d{1,3}:\d{1,3})\b", llm_output)
    if len(set(refs_found)) == 1:
        ref = refs_found[0]
        # Strip the ref and any labels, keep the remaining text as the reflection
        cleaned = re.sub(r"(?:VERSE[_ ]?REF|REFLECTION|Verse)\s*:?\s*", "", llm_output, flags=re.IGNORECASE)
        cleaned = cleaned.replace(ref, "").strip().strip(":")
        if len(cleaned) > 50:  # Must have substantial reflection text
            return [(ref, cleaned.strip())]

    return []


def check_refs_valid(blocks: list[tuple[str, str]], allowed_refs: set[str], full_output: str) -> bool:
    if not blocks:
        return False
    if any(ref not in allowed_refs for ref, _ in blocks):
        return False
    all_refs_mentioned = set(re.findall(r"\b(\d{1,3}:\d{1,3})\b", full_output))
    if all_refs_mentioned - allowed_refs:
        return False
    return True


def check_no_forbidden_language(text: str) -> tuple[bool, str | None]:
    all_patterns = (
        [(p, "affirming") for p in AFFIRMATION_PATTERNS] +
        [(p, "fatwa-style") for p in FATWA_PATTERNS] +
        [(p, "affirming (Arabic)") for p in ARABIC_AFFIRMATION_PATTERNS] +
        [(p, "fatwa-style (Arabic)") for p in ARABIC_FATWA_PATTERNS]
    )
    for pattern, kind in all_patterns:
        if re.search(pattern, text, re.IGNORECASE):
            return False, f"{kind} language detected ({pattern})"
    return True, None


def validate(llm_output: str, allowed_refs: set[str]) -> tuple[bool, list[tuple[str, str]], str | None]:
    blocks = extract_blocks(llm_output)
    if not check_refs_valid(blocks, allowed_refs, llm_output):
        return False, blocks, "invalid or missing verse refs"
    ok, reason = check_no_forbidden_language(llm_output)
    if not ok:
        return False, blocks, reason
    return True, blocks, None


def get_display_text(reflection_en: str, target_lang_code: str) -> str:
    if target_lang_code == "en":
        return reflection_en
    target_name = LANG_NAMES.get(target_lang_code, target_lang_code)
    try:
        return translate_text(reflection_en, target_name)
    except Exception:
        return reflection_en


def get_verse_translation_for_lang(v: dict, lang_code: str) -> tuple[str, str]:
    if lang_code == "ar":
        return "Arabic", v["arabic"]
    elif lang_code == "fr":
        return "French", v.get("french") or v["english"]
    else:
        return "English", v["english"]


def clean_raw_chunk_text(text: str) -> str:
    """Strip scraped metadata tags (e.g. 'سورة لقمانآية 33') from raw DB chunks."""
    text = re.sub(r'سورة\s*[\u0600-\u06FF]+\s*آية\s*\d+', '', text)
    text = re.sub(r'سورة\s*[\u0600-\u06FF]+\s*ا[يی]ة\s*\d+', '', text)
    text = re.sub(r'\*[^*]+\*', '', text)  # Remove *bold markers*
    return text.strip()


def get_top_group(chunks: list[dict]) -> tuple[list[dict], list[dict]]:
    if not chunks:
        return [], []
    best = chunks[0]["distance"]
    top_group = [c for c in chunks if c["distance"] <= best + CLOSE_DELTA]
    top_refs = set(c["verse_ref"] for c in top_group)
    remaining = [c for c in chunks if c["verse_ref"] not in top_refs]
    return top_group, remaining


# ---------- CANDIDATE QUEUE (per Streamlit session) ----------
_QUEUE_KEY = "reflection_candidate_queue"
_FALLBACK_QUEUE: dict = {}


def _queue_store():
    """Return the store backing the candidate queue.

    Inside a Streamlit run this is st.session_state, so concurrent users never
    share a queue -- the FastAPI version kept it in one process-wide JSON file.
    Outside a run context (scripts, tests) it falls back to a module-level dict.
    """
    try:
        from streamlit.runtime.scriptrunner import get_script_run_ctx
        if get_script_run_ctx() is not None:
            return st.session_state
    except Exception:
        pass
    return _FALLBACK_QUEUE


def save_candidate_queue(state: dict):
    _queue_store()[_QUEUE_KEY] = state


def load_candidate_queue() -> dict | None:
    return _queue_store().get(_QUEUE_KEY)


def clear_candidate_queue():
    store = _queue_store()
    if _QUEUE_KEY in store:
        del store[_QUEUE_KEY]


# ---------- MAIN PIPELINE RUN FUNCTION FOR API ----------
def run_reflection_pipeline(situation: str, engine_name: str = "multilingual") -> dict:
    if engine_name not in ENGINES:
        engine_name = "multilingual"
    engine_cfg = ENGINES[engine_name]

    detected_lang = detect_situation_language(situation)
    lang_name = LANG_NAMES.get(detected_lang, detected_lang)

    log = {"engine": engine_name, "situation": situation, "detected_lang": detected_lang}

    if engine_cfg["translate_query"] and detected_lang != "ar":
        try:
            query_text = translate_text(situation, "Arabic")
        except Exception:
            query_text = situation
    else:
        query_text = situation

    raw_chunks = retrieve_chunks(query_text, engine_cfg)
    chunks = apply_seuil(raw_chunks)

    if not chunks:
        res = {
            "status": "no_match",
            "situation": situation,
            "engine": engine_name,
            "detected_lang": detected_lang,
            "lang_name": lang_name,
            "message": f"No sufficiently close Quranic reflection matches found for this situation (distances > {SEUIL}).",
            "results": [],
            "queued_count": 0,
        }
        log["outcome"] = "no_match"
        log_event(log)
        return res

    best_distance = chunks[0]["distance"]
    conf_label = confidence_label(best_distance)

    # De-duplicate chunks by verse_ref, keeping the closest one
    seen_refs = set()
    unique_chunks = []
    for c in chunks:
        if c["verse_ref"] not in seen_refs:
            seen_refs.add(c["verse_ref"])
            unique_chunks.append(c)

    # Iterate through candidate verses one by one until the LLM succeeds
    results_items = []
    remaining_for_queue = []
    llm_succeeded = False

    for i, candidate in enumerate(unique_chunks):
        ref = candidate["verse_ref"]
        try:
            verses = {v["ref"]: v for v in get_verses([ref])}
        except Exception as e:
            print(f"Skipping verse {ref}: DB lookup failed: {e}")
            continue

        v = verses[ref]
        prompt = build_prompt(situation, [candidate], verses, ambiguous=False)

        llm_ok = False
        blocks = []
        fail_reason = None

        for attempt in range(2):
            try:
                llm_output = call_llama(prompt)
                is_valid, extracted_blocks, fail_reason = validate(llm_output, {ref})
                if is_valid and extracted_blocks:
                    llm_ok = True
                    blocks = extracted_blocks
                    break
            except Exception as e:
                fail_reason = str(e)
                break

        if llm_ok:
            for block_ref, reflection_en in blocks:
                display_text = get_display_text(reflection_en, detected_lang)
                trans_label, translation = get_verse_translation_for_lang(v, detected_lang)
                results_items.append({
                    "verse_ref": block_ref,
                    "surah_name_en": v["surah_name_en"],
                    "surah_name_ar": v["surah_name_ar"],
                    "surah_trans": v["surah_trans"],
                    "arabic": v["arabic"],
                    "translation_label": trans_label,
                    "translation": translation,
                    "reflection": display_text,
                    "category": candidate.get("category", "General"),
                    "distance": candidate.get("distance", 0.0),
                    "is_fallback": False,
                })
            llm_succeeded = True
            # Remaining chunks go to the queue
            remaining_for_queue = unique_chunks[i + 1:]
            break
        else:
            print(f"LLM failed for verse {ref} (reason: {fail_reason}). Trying next candidate...")
            continue

    # If NO verse worked with the LLM, return a "needs more context" message
    if not llm_succeeded:
        res = {
            "status": "no_match",
            "situation": situation,
            "engine": engine_name,
            "detected_lang": detected_lang,
            "lang_name": lang_name,
            "message": "The AI was unable to generate a meaningful reflection for the matched verses. Please try providing more context or detail about your situation.",
            "results": [],
            "queued_count": 0,
        }
        log["outcome"] = "llm_exhausted"
        log_event(log)
        return res

    used_ref = results_items[0]["verse_ref"]
    same_verse_queue = []
    # Find chunks for the same verse that were NOT used (comparing by text to avoid identical chunks)
    for c in chunks:
        if c["verse_ref"] == used_ref and c["text"] != candidate["text"]:
            same_verse_queue.append(c)
    
    new_verse_queue = remaining_for_queue  # these are already deduplicated in unique_chunks
    same_verse_count = len(same_verse_queue)
    new_verse_count = len(new_verse_queue)

    log["outcome"] = "success"
    log["final_refs"] = [item["verse_ref"] for item in results_items]
    log_event(log)

    # Save to history DB FIRST so we can store the history_id in the state
    history_id = add_history_entry(
        situation=situation,
        engine=engine_name,
        detected_lang=detected_lang,
        confidence_label=conf_label,
        best_distance=best_distance,
        results_json=json.dumps(results_items, ensure_ascii=False),
        queued_count=same_verse_count + new_verse_count
    )

    state = {
        "history_id": history_id,
        "situation": situation,
        "detected_lang": detected_lang,
        "engine": engine_name,
        "same_verse_queue": same_verse_queue,
        "new_verse_queue": new_verse_queue
    }
    save_candidate_queue(state)

    return {
        "status": "success",
        "history_id": history_id,
        "situation": situation,
        "engine": engine_name,
        "detected_lang": detected_lang,
        "lang_name": lang_name,
        "confidence_label": conf_label,
        "best_distance": round(best_distance, 4),
        "results": results_items,
        "same_verse_count": same_verse_count,
        "new_verse_count": new_verse_count,
        "outcome": "success",
    }


def explore_next_candidate_verse(explore_type: str = "new_verse") -> dict:
    state = load_candidate_queue()
    if not state:
        return {"status": "empty", "message": "No remaining queued candidate verses."}

    target_queue = "same_verse_queue" if explore_type == "same_verse" else "new_verse_queue"
    
    if not state.get(target_queue) or len(state[target_queue]) == 0:
        return {"status": "empty", "message": f"No remaining items in {explore_type}."}

    item = state[target_queue].pop(0)
    ref = item["verse_ref"]
    detected_lang = state["detected_lang"]
    situation = state["situation"]

    verses = {ref: get_verses([ref])[0]}
    v = verses[ref]
    fake_chunk = {
        "verse_ref": ref,
        "text": item["text"],
        "category": item.get("category", "General"),
        "distance": item.get("distance", 0.0),
    }
    prompt = build_prompt(situation, [fake_chunk], verses, ambiguous=False)

    try:
        llm_output = call_llama(prompt)
        is_valid, blocks, _ = validate(llm_output, {ref})
        if is_valid and blocks:
            display_text = get_display_text(blocks[0][1], detected_lang)
            is_fallback = False
        else:
            display_text = clean_raw_chunk_text(item["text"])
            is_fallback = True
    except Exception:
        display_text = clean_raw_chunk_text(item["text"])
        is_fallback = True

    trans_label, translation = get_verse_translation_for_lang(v, detected_lang)

    save_candidate_queue(state)

    result_item = {
        "verse_ref": ref,
        "surah_name_en": v["surah_name_en"],
        "surah_name_ar": v["surah_name_ar"],
        "surah_trans": v["surah_trans"],
        "arabic": v["arabic"],
        "translation_label": trans_label,
        "translation": translation,
        "reflection": display_text,
        "category": item.get("category", "General"),
        "distance": item.get("distance", 0.0),
        "is_fallback": is_fallback,
    }

    same_count = len(state.get("same_verse_queue", []))
    new_count = len(state.get("new_verse_queue", []))

    history_id = state.get("history_id")
    if history_id:
        append_result_to_history(history_id, result_item, same_count + new_count)

    return {
        "status": "success",
        "result": result_item,
        "same_verse_count": same_count,
        "new_verse_count": new_count
    }


# ---------- DB CRUD OPERATIONS ----------
def add_history_entry(situation, engine, detected_lang, confidence_label, best_distance, results_json, queued_count):
    conn = sqlite3.connect(USER_DB_PATH)
    c = conn.cursor()
    now_iso = datetime.datetime.now().isoformat()
    c.execute("""
        INSERT INTO history (timestamp, situation, engine, detected_lang, confidence_label, best_distance, results_json, queued_count)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (now_iso, situation, engine, detected_lang, confidence_label, best_distance, results_json, queued_count))
    conn.commit()
    history_id = c.lastrowid
    conn.close()
    return history_id

def append_result_to_history(history_id: int, new_result: dict, queued_count: int):
    conn = sqlite3.connect(USER_DB_PATH)
    c = conn.cursor()
    row = c.execute("SELECT results_json FROM history WHERE id = ?", (history_id,)).fetchone()
    if row:
        try:
            results = json.loads(row[0])
            results.append(new_result)
            c.execute("UPDATE history SET results_json = ?, queued_count = ? WHERE id = ?", 
                      (json.dumps(results, ensure_ascii=False), queued_count, history_id))
            conn.commit()
        except Exception as e:
            print("Failed to append to history:", e)
    conn.close()


def get_all_history() -> list[dict]:
    conn = sqlite3.connect(USER_DB_PATH)
    c = conn.cursor()
    rows = c.execute("SELECT id, timestamp, situation, engine, detected_lang, confidence_label, best_distance, results_json, queued_count FROM history ORDER BY id DESC").fetchall()
    conn.close()

    history_list = []
    for r in rows:
        try:
            res_items = json.loads(r[7])
        except Exception:
            res_items = []
        history_list.append({
            "id": r[0],
            "timestamp": r[1],
            "situation": r[2],
            "engine": r[3],
            "detected_lang": r[4],
            "confidence_label": r[5],
            "best_distance": r[6],
            "results": res_items,
            "queued_count": r[8],
        })
    return history_list


def delete_history_entry(history_id: int):
    conn = sqlite3.connect(USER_DB_PATH)
    c = conn.cursor()
    c.execute("DELETE FROM history WHERE id = ?", (history_id,))
    conn.commit()
    conn.close()


def save_verse_item(verse_ref, surah_name, arabic_text, translation_text, reflection_text, category, notes="", history_id=None):
    conn = sqlite3.connect(USER_DB_PATH)
    c = conn.cursor()
    now_iso = datetime.datetime.now().isoformat()

    existing = c.execute("SELECT id FROM saved_verses WHERE verse_ref = ? AND reflection_text = ?", (verse_ref, reflection_text)).fetchone()
    if existing:
        conn.close()
        return existing[0]

    c.execute("""
        INSERT INTO saved_verses (timestamp, verse_ref, surah_name, arabic_text, translation_text, reflection_text, category, notes, history_id)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (now_iso, verse_ref, surah_name, arabic_text, translation_text, reflection_text, category, notes, history_id))
    conn.commit()
    saved_id = c.lastrowid
    conn.close()
    return saved_id


def get_all_saved_verses() -> list[dict]:
    conn = sqlite3.connect(USER_DB_PATH)
    c = conn.cursor()
    rows = c.execute("SELECT id, timestamp, verse_ref, surah_name, arabic_text, translation_text, reflection_text, category, notes, history_id FROM saved_verses ORDER BY id DESC").fetchall()
    conn.close()

    saved_list = []
    for r in rows:
        saved_list.append({
            "id": r[0],
            "timestamp": r[1],
            "verse_ref": r[2],
            "surah_name": r[3],
            "arabic_text": r[4],
            "translation_text": r[5],
            "reflection_text": r[6],
            "category": r[7],
            "notes": r[8] or "",
            "history_id": r[9],
        })
    return saved_list


def update_saved_verse_note(saved_id: int, notes: str):
    conn = sqlite3.connect(USER_DB_PATH)
    c = conn.cursor()
    c.execute("UPDATE saved_verses SET notes = ? WHERE id = ?", (notes, saved_id))
    conn.commit()
    conn.close()


def delete_saved_verse_item(saved_id: int):
    conn = sqlite3.connect(USER_DB_PATH)
    c = conn.cursor()
    c.execute("DELETE FROM saved_verses WHERE id = ?", (saved_id,))
    conn.commit()
    conn.close()
