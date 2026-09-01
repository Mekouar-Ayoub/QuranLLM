import sys
import os
from pathlib import Path

# Add quran-database to sys.path so backend_engine can import DBs and modules smoothly
BASE_DIR = Path(__file__).resolve().parent
QURAN_DB_DIR = BASE_DIR / "quran-database"
sys.path.insert(0, str(QURAN_DB_DIR))

from fastapi import FastAPI, HTTPException, Body
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel
from typing import Optional, List

import backend_engine

app = FastAPI(title="QuranLLM Web API")

# Serve static directory
STATIC_DIR = BASE_DIR / "static"
STATIC_DIR.mkdir(exist_ok=True)

class ReflectRequest(BaseModel):
    situation: str
    engine: str = "multilingual"

class SaveVerseRequest(BaseModel):
    verse_ref: str
    surah_name: str
    arabic_text: str
    translation_text: str
    reflection_text: str
    category: Optional[str] = "General"
    notes: Optional[str] = ""
    history_id: Optional[int] = None

class NoteUpdateRequest(BaseModel):
    notes: str

@app.post("/api/reflect")
def api_reflect(req: ReflectRequest):
    if not req.situation or not req.situation.strip():
        raise HTTPException(status_code=400, detail="Situation text is required")
    try:
        res = backend_engine.run_reflection_pipeline(req.situation.strip(), req.engine)
        return res
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

class ExploreNextRequest(BaseModel):
    explore_type: str  # "same_verse" or "new_verse"

@app.post("/api/explore_next")
def api_explore_next(req: ExploreNextRequest):
    try:
        res = backend_engine.explore_next_candidate_verse(req.explore_type)
        return res
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/history")
def api_get_history():
    try:
        return backend_engine.get_all_history()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.delete("/api/history/{history_id}")
def api_delete_history(history_id: int):
    try:
        backend_engine.delete_history_entry(history_id)
        return {"status": "success", "message": f"History item {history_id} deleted."}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/saved")
def api_get_saved():
    try:
        return backend_engine.get_all_saved_verses()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/saved")
def api_save_verse(req: SaveVerseRequest):
    try:
        saved_id = backend_engine.save_verse_item(
            verse_ref=req.verse_ref,
            surah_name=req.surah_name,
            arabic_text=req.arabic_text,
            translation_text=req.translation_text,
            reflection_text=req.reflection_text,
            category=req.category,
            notes=req.notes,
            history_id=req.history_id
        )
        return {"status": "success", "saved_id": saved_id}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.put("/api/saved/{saved_id}/notes")
def api_update_saved_notes(saved_id: int, req: NoteUpdateRequest):
    try:
        backend_engine.update_saved_verse_note(saved_id, req.notes)
        return {"status": "success"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.delete("/api/saved/{saved_id}")
def api_delete_saved(saved_id: int):
    try:
        backend_engine.delete_saved_verse_item(saved_id)
        return {"status": "success", "message": f"Saved verse {saved_id} deleted."}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Mount static files & root route
app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")

@app.get("/")
def read_root():
    return FileResponse(str(STATIC_DIR / "index.html"))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)
