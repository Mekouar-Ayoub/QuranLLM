"""
Streamlit UI for the Quranic reflection engine (RAG: ChromaDB + Ollama).

Replaces the standalone FastAPI service: every endpoint of server.py maps onto
a control below, and the four views of static/index.html (Reflect / History /
Saved / Logs) become the four tabs. All logic stays in utils/reflection_engine.py.
"""
import os
import sys
import json

import streamlit as st

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils import reflection_engine as engine

st.set_page_config(page_title="Réflexion Coranique", page_icon="🕋", layout="wide")

st.markdown(
    '<link href="https://fonts.googleapis.com/css2?family=Amiri+Quran&family=Amiri:ital@0;1&display=swap" rel="stylesheet">',
    unsafe_allow_html=True,
)

ACCENT = "#1a237e"

ENGINE_LABELS = {
    "multilingual": "Multilingue — paraphrase-multilingual-MiniLM",
    "arabic": "Arabe — Arabic-labse-Matryoshka",
}

CATEGORIES = ["General", "Patience", "Gratitude", "Épreuve", "Prière", "Famille", "Travail"]

# Extra verses pulled in via "explore next"; kept alongside the current result.
st.session_state.setdefault("extra_results", [])


# ------------------------------------------------------------------------------
# 1. DATA READINESS (the vector stores and quran.db ship via Git LFS)
# ------------------------------------------------------------------------------
def _is_lfs_pointer(path: str) -> bool:
    """A file still stored as an LFS pointer is ~130 bytes of text, not a database."""
    try:
        with open(path, "rb") as f:
            return f.read(43).startswith(b"version https://git-lfs")
    except OSError:
        return False


def check_data():
    required = [
        engine.DB_PATH,
        os.path.join(engine.DATA_DIR, "chroma_db", "chroma.sqlite3"),
        os.path.join(engine.DATA_DIR, "chroma_db_arabic", "chroma.sqlite3"),
    ]
    missing = [p for p in required if not os.path.exists(p)]
    pointers = [p for p in required if os.path.exists(p) and _is_lfs_pointer(p)]
    return (not missing and not pointers), missing, pointers


# ------------------------------------------------------------------------------
# 2. RENDERING HELPERS
# ------------------------------------------------------------------------------
def render_verse(item: dict, key_prefix: str, history_id=None, allow_save: bool = True):
    """One verse card: Arabic, translation, reflection, and a save form."""
    header = f"{item['verse_ref']} — {item.get('surah_name_en', '')}"
    if item.get("surah_name_ar"):
        header += f" ({item['surah_name_ar']})"

    st.markdown(
        f"<div style='background:{ACCENT};color:white;padding:14px 20px;"
        f"border-radius:10px 10px 0 0;font-size:16px;font-weight:600;'>{header}</div>",
        unsafe_allow_html=True,
    )
    st.markdown(
        f"<div style='background:#f5f6fa;padding:20px 24px;border-radius:0 0 10px 10px;"
        f"margin-bottom:10px;'>"
        f"<div style=\"font-family:'Amiri Quran',serif;font-size:26px;line-height:2.1;"
        f"direction:rtl;text-align:right;color:#111;\">{item['arabic']}</div>"
        f"<hr style='border:none;border-top:1px solid #ddd;margin:14px 0;'>"
        f"<div style='font-size:15px;color:#333;'><em>{item.get('translation_label', '')}</em> : "
        f"{item.get('translation') or ''}</div>"
        f"<hr style='border:none;border-top:1px solid #ddd;margin:14px 0;'>"
        f"<div style='font-size:16px;line-height:1.8;color:#111;'>{item['reflection']}</div>"
        f"</div>",
        unsafe_allow_html=True,
    )

    meta = [f"Catégorie : {item.get('category', 'General')}"]
    if item.get("distance") is not None:
        meta.append(f"distance {round(float(item['distance']), 4)}")
    if item.get("is_fallback"):
        meta.append("⚠️ texte brut (le modèle n'a pas produit de réflexion valide)")
    st.caption(" · ".join(meta))

    if not allow_save:
        return

    with st.expander("💾 Enregistrer ce verset"):
        cat = st.selectbox("Catégorie", CATEGORIES, key=f"{key_prefix}_cat")
        notes = st.text_area("Notes personnelles", key=f"{key_prefix}_notes", height=80)
        if st.button("Enregistrer", key=f"{key_prefix}_save", use_container_width=True):
            saved_id = engine.save_verse_item(
                verse_ref=item["verse_ref"],
                surah_name=item.get("surah_name_en", ""),
                arabic_text=item["arabic"],
                translation_text=item.get("translation") or "",
                reflection_text=item["reflection"],
                category=cat,
                notes=notes,
                history_id=history_id,
            )
            st.success(f"Enregistré (#{saved_id}).")


def ollama_hint(err: Exception):
    st.error(f"Le modèle local est injoignable : {err}")
    st.info(
        f"Cette page utilise Ollama (`{engine.OLLAMA_MODEL}`) sur {engine.OLLAMA_URL}.\n\n"
        f"Démarrez-le puis réessayez :\n\n```\nollama serve\nollama pull {engine.OLLAMA_MODEL}\n```"
    )


# ------------------------------------------------------------------------------
# 3. HEADER
# ------------------------------------------------------------------------------
st.markdown(
    f"<div style='text-align:center;padding:20px 0 10px;'>"
    f"<h2 style='color:{ACCENT};'>🕋 Réflexion Coranique</h2>"
    f"<p style='color:#555;font-size:16px;'>Décrivez une situation ; le moteur recherche les "
    f"réflexions coraniques les plus proches et en propose une lecture.</p></div>",
    unsafe_allow_html=True,
)

ready, missing, pointers = check_data()
if not ready:
    st.warning("Les données vectorielles ne sont pas encore disponibles localement.")
    if pointers:
        st.markdown(
            "Ces fichiers sont encore des pointeurs Git LFS. Récupérez-les (~785 Mo) :\n\n"
            "```\ngit lfs pull\n```"
        )
        for p in pointers:
            st.caption(f"• {os.path.relpath(p, engine.PROJECT_ROOT)}")
    for p in missing:
        st.caption(f"• manquant : {os.path.relpath(p, engine.PROJECT_ROOT)}")
    st.stop()

tab_reflect, tab_history, tab_saved, tab_logs = st.tabs(
    ["🧭 Réflexion", "🕒 Historique", "⭐ Enregistrés", "📜 Journal"]
)

# ------------------------------------------------------------------------------
# 4. TAB — REFLECT  (POST /api/reflect, POST /api/explore_next)
# ------------------------------------------------------------------------------
with tab_reflect:
    situation = st.text_area(
        "Votre situation",
        placeholder="Je me sens dépassé par le travail et j'ai du mal à concilier mes "
                    "responsabilités avec ma pratique spirituelle...",
        height=130,
    )
    col_engine, col_go = st.columns([3, 1])
    with col_engine:
        engine_name = st.selectbox(
            "Moteur de recherche",
            list(ENGINE_LABELS.keys()),
            format_func=lambda k: ENGINE_LABELS[k],
        )
    with col_go:
        st.markdown("<br>", unsafe_allow_html=True)
        launch = st.button("🔍 Rechercher", use_container_width=True, type="primary")

    if launch:
        if not situation.strip():
            st.warning("Merci de décrire une situation.")
        else:
            with st.spinner("Recherche et génération de la réflexion..."):
                try:
                    st.session_state.reflection = engine.run_reflection_pipeline(
                        situation.strip(), engine_name
                    )
                    st.session_state.extra_results = []
                except RuntimeError as e:
                    ollama_hint(e)
                    st.session_state.pop("reflection", None)
                except Exception as e:
                    st.error(f"Échec du pipeline : {e}")
                    st.session_state.pop("reflection", None)

    res = st.session_state.get("reflection")
    if res:
        if res["status"] == "no_match":
            st.info(res["message"])
        else:
            b1, b2, b3 = st.columns(3)
            b1.metric("Confiance", res["confidence_label"])
            b2.metric("Distance", res["best_distance"])
            b3.metric("Langue détectée", res.get("lang_name", res["detected_lang"]))
            st.markdown("---")

            for i, item in enumerate(res["results"]):
                render_verse(item, f"res{res.get('history_id')}_{i}", res.get("history_id"))

            for j, item in enumerate(st.session_state.get("extra_results", [])):
                render_verse(item, f"extra{res.get('history_id')}_{j}", res.get("history_id"))

            same_n = res.get("same_verse_count", 0)
            new_n = res.get("new_verse_count", 0)
            if same_n or new_n:
                st.markdown("---")
                st.markdown("##### Explorer d'autres pistes")

                def explore(kind: str):
                    with st.spinner("Génération..."):
                        try:
                            out = engine.explore_next_candidate_verse(kind)
                        except RuntimeError as e:
                            ollama_hint(e)
                            return
                        except Exception as e:
                            st.error(f"Échec : {e}")
                            return
                    if out["status"] != "success":
                        st.info(out.get("message", "Plus aucun candidat."))
                        return
                    st.session_state.extra_results.append(out["result"])
                    res["same_verse_count"] = out["same_verse_count"]
                    res["new_verse_count"] = out["new_verse_count"]
                    st.rerun()

                e1, e2 = st.columns(2)
                with e1:
                    if st.button(f"Autre réflexion sur ce verset ({same_n})",
                                 disabled=same_n == 0, use_container_width=True):
                        explore("same_verse")
                with e2:
                    if st.button(f"Un autre verset ({new_n})",
                                 disabled=new_n == 0, use_container_width=True):
                        explore("new_verse")

# ------------------------------------------------------------------------------
# 5. TAB — HISTORY  (GET /api/history, DELETE /api/history/{id})
# ------------------------------------------------------------------------------
with tab_history:
    query = st.text_input("Rechercher dans l'historique",
                          placeholder="mot-clé ou référence (ex : 2:286)")
    try:
        history = engine.get_all_history()
    except Exception as e:
        history = []
        st.error(f"Lecture de l'historique impossible : {e}")

    if query:
        q = query.lower()
        history = [h for h in history
                   if q in h["situation"].lower()
                   or any(q in r["verse_ref"] for r in h["results"])]

    if not history:
        st.info("Aucune réflexion enregistrée pour l'instant.")
    for h in history:
        with st.expander(f"{h['timestamp'][:19]} — {h['situation'][:70]}"):
            st.caption(
                f"Moteur : {h['engine']} · langue : {h['detected_lang']} · "
                f"{h['confidence_label']} · {h['queued_count']} candidat(s) en attente"
            )
            st.write(h["situation"])
            for i, item in enumerate(h["results"]):
                render_verse(item, f"hist{h['id']}_{i}", h["id"])
            if st.button("🗑️ Supprimer cette entrée", key=f"delhist{h['id']}"):
                engine.delete_history_entry(h["id"])
                st.rerun()

# ------------------------------------------------------------------------------
# 6. TAB — SAVED  (GET/POST /api/saved, PUT notes, DELETE)
# ------------------------------------------------------------------------------
with tab_saved:
    squery = st.text_input("Rechercher dans les versets enregistrés",
                           placeholder="référence, texte ou note")
    try:
        saved = engine.get_all_saved_verses()
    except Exception as e:
        saved = []
        st.error(f"Lecture des versets enregistrés impossible : {e}")

    if squery:
        q = squery.lower()
        saved = [s for s in saved
                 if q in s["verse_ref"].lower()
                 or q in (s["notes"] or "").lower()
                 or q in (s["reflection_text"] or "").lower()]

    if not saved:
        st.info("Aucun verset enregistré.")
    for s in saved:
        with st.expander(f"{s['verse_ref']} — {s['surah_name']} · {s['category']}"):
            st.markdown(
                f"<div style=\"font-family:'Amiri Quran',serif;font-size:24px;line-height:2;"
                f"direction:rtl;text-align:right;\">{s['arabic_text']}</div>",
                unsafe_allow_html=True,
            )
            st.write(s["translation_text"])
            st.markdown(f"> {s['reflection_text']}")
            new_notes = st.text_area("Notes", value=s["notes"], key=f"note{s['id']}", height=80)
            c1, c2 = st.columns(2)
            if c1.button("Mettre à jour la note", key=f"upd{s['id']}", use_container_width=True):
                engine.update_saved_verse_note(s["id"], new_notes)
                st.success("Note mise à jour.")
            if c2.button("🗑️ Supprimer", key=f"del{s['id']}", use_container_width=True):
                engine.delete_saved_verse_item(s["id"])
                st.rerun()

# ------------------------------------------------------------------------------
# 7. TAB — LOGS  (query_log.jsonl written by the engine)
# ------------------------------------------------------------------------------
with tab_logs:
    st.caption(f"Source : {os.path.relpath(engine.LOG_FILE, engine.PROJECT_ROOT)}")
    if not os.path.exists(engine.LOG_FILE):
        st.info("Aucun journal pour l'instant.")
    else:
        with open(engine.LOG_FILE, encoding="utf-8") as f:
            lines = f.readlines()[-100:]
        rows = []
        for line in reversed(lines):
            try:
                rows.append(json.loads(line))
            except json.JSONDecodeError:
                continue
        if rows:
            st.dataframe(rows, use_container_width=True)
        else:
            st.info("Aucun journal exploitable.")
