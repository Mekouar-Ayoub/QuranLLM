"""
Download Sahih Bukhari + Sahih Muslim from fawazahmed0/hadith-api (no API key needed).
Saves structured JSON to data/hadiths/ and builds SBERT embeddings into
data/hadith_embeddings.npy + data/hadith_corpus.pkl.

Run once: python scripts/download_hadiths.py
"""
import os, sys, json, time, pickle
import requests
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

BASE_DIR  = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR  = os.path.join(BASE_DIR, "data")
HAD_DIR   = os.path.join(DATA_DIR, "hadiths")
EMB_CACHE = os.path.join(DATA_DIR, "hadith_embeddings.npy")
CRP_CACHE = os.path.join(DATA_DIR, "hadith_corpus.pkl")

CDN = "https://cdn.jsdelivr.net/gh/fawazahmed0/hadith-api@1/editions/{}.min.json"

COLLECTIONS = {
    "eng-bukhari": "Sahih al-Bukhari",
    "eng-muslim":  "Sahih Muslim",
    "eng-abudawud": "Sunan Abu Dawud",
    "eng-tirmidhi": "Jami at-Tirmidhi",
    "eng-ibnmajah": "Sunan Ibn Majah",
}

SBERT_MODEL = "paraphrase-multilingual-MiniLM-L12-v2"


def fetch_collection(key: str, name: str) -> list:
    out_path = os.path.join(HAD_DIR, f"{key}.json")
    if os.path.exists(out_path):
        print(f"  Already downloaded: {key}")
        with open(out_path, encoding="utf-8") as f:
            return json.load(f)

    url = CDN.format(key)
    print(f"  Downloading {name} from CDN… ", end="", flush=True)
    for attempt in range(3):
        try:
            r = requests.get(url, timeout=60)
            r.raise_for_status()
            data = r.json()
            break
        except Exception as e:
            if attempt == 2:
                print(f"FAILED ({e})")
                return []
            time.sleep(2)

    hadiths_raw = data.get("hadiths", [])
    structured = []
    for h in hadiths_raw:
        text = h.get("text", "").strip()
        if not text:
            continue
        grades = h.get("grades", [])
        grade = grades[0].get("grade", "") if grades else ""
        structured.append({
            "id": h.get("hadithnumber"),
            "collection_key": key,
            "collection_name": name,
            "text": text,
            "arabic": h.get("arab", ""),
            "grade": grade,
        })

    os.makedirs(HAD_DIR, exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(structured, f, ensure_ascii=False)
    print(f"{len(structured)} hadiths saved.")
    return structured


def build_embeddings(corpus: list):
    print(f"\nBuilding embeddings for {len(corpus)} hadiths…")
    from sentence_transformers import SentenceTransformer
    model = SentenceTransformer(SBERT_MODEL)
    texts = [h["text"][:512] for h in corpus]   # truncate very long texts
    embeddings = model.encode(texts, batch_size=128, show_progress_bar=True,
                               convert_to_numpy=True)
    np.save(EMB_CACHE, embeddings)
    with open(CRP_CACHE, "wb") as f:
        pickle.dump(corpus, f)
    print(f"Saved: {EMB_CACHE} ({embeddings.shape})")
    print(f"Saved: {CRP_CACHE}")
    return embeddings


def main():
    all_hadiths = []
    for key, name in COLLECTIONS.items():
        hadiths = fetch_collection(key, name)
        all_hadiths.extend(hadiths)

    print(f"\nTotal hadiths collected: {len(all_hadiths)}")

    if os.path.exists(EMB_CACHE) and os.path.exists(CRP_CACHE):
        with open(CRP_CACHE, "rb") as f:
            existing = pickle.load(f)
        if len(existing) == len(all_hadiths):
            print("Embedding cache is up to date, nothing to rebuild.")
            return
        print("Corpus size changed — rebuilding embeddings.")

    build_embeddings(all_hadiths)
    print("\nDone. Restart Streamlit to activate hadith search.")


if __name__ == "__main__":
    main()
