# Quran Study Platform

A comprehensive, multilingual platform for Quran study with LLM-powered features.
Everything runs as a single Streamlit app.

## Features

1. **LLM Text Generation**: GPT-2 and Llama models trained on the Quran
2. **Q&A System** (`pages/1`): Islamic Q&A with an LLM cascade, SBERT semantic verse search and hadith retrieval
3. **Tadabur** (تدبر) (`pages/2`): Word-by-word definitions, backed by a root-meaning dictionary
4. **Tartil** (ترتيل) (`pages/3`): Search all occurrences of words/phrases
5. **Tajwid** (تجويد) (`pages/4`): Numerical analysis of Arabic letters (Abjad)
6. **Translations** (`pages/5`): Browse and contribute translations
7. **Audio Recitation** (`pages/6`): Verse-by-verse recitation playback
8. **Audio & Tajwid** (`pages/7`): Compare your recitation against a professional Qari using wav2vec2
9. **Quranic Reflection** (`pages/8`): Describe a life situation and retrieve the closest Quranic reflections (RAG over ChromaDB, with anti-hallucination guardrails)

## Setup

### 1. Install dependencies
```bash
pip install -r requirements.txt
```

### 2. Fetch the vector stores (Git LFS)

The reflection feature (`pages/8`) needs `quran-database/`, which is tracked with
Git LFS — roughly 785 MB of Quran database and Chroma vector stores.

```bash
git lfs install
git lfs pull
```

Without this, `quran-database/quran.db` and the Chroma stores stay as small text
pointer files; page 8 detects that and tells you what to run. The other eight
features work fine without it.

### 3. Install Ollama (reflection feature only)

Page 8 generates its reflections with a local model:

```bash
ollama serve
ollama pull llama3.2:3b
```

The engine expects Ollama at `http://localhost:11434`. See `OLLAMA_URL` and
`OLLAMA_MODEL` in `utils/reflection_engine.py` to point it elsewhere.

### 4. Populate the platform database

The platform database is SQLite — no external database server is required.

```bash
python scripts/populate_db.py
```

### 5. Run the application
```bash
streamlit run app.py
```

## Project Structure

```
QuranLLM/
├── data/
│   ├── quran.json              # Full Quran text
│   ├── quran_en.json           # English translations
│   ├── quran_corpus.txt        # Plain text for training
│   ├── quran_questions.csv     # Q&A dataset
│   ├── root_meanings.json      # Arabic root dictionary
│   └── hadiths/                # Bukhari, Muslim, Abu Dawud, Tirmidhi, Ibn Majah
├── models/
│   ├── quran_tokenizer/        # Trained tokenizer
│   ├── gpt2_quran/             # Trained GPT-2 model
│   └── llama_quran/            # Trained Llama model
├── quran-database/             # Git LFS — reflection engine data
│   ├── quran.db                # Verses, surahs and translation editions
│   ├── chroma_db/              # Multilingual vector store
│   └── chroma_db_arabic/       # Arabic vector store
├── scripts/
│   ├── train_tokenizer.py      # Train BPE tokenizer
│   ├── train_gpt2.py           # Train GPT-2
│   ├── train_gpt2_qa.py        # Fine-tune GPT-2 for Q&A
│   ├── train_llama.py          # Train Llama
│   ├── train_llama_qa.py       # Fine-tune Llama for Q&A
│   ├── download_qa_questions.py# Download Q&A dataset
│   ├── download_hadiths.py     # Download hadith collections
│   ├── seed_answers.py         # Seed the answer knowledge base
│   └── populate_db.py          # Populate the SQLite platform database
├── pages/
│   ├── 1_qa_system.py          # Islamic Q&A interface
│   ├── 2_tadabur.py            # Definitions
│   ├── 3_tartil.py             # Search
│   ├── 4_tajwid.py             # Numerical analysis
│   ├── 5_translations.py       # Translation browser
│   ├── 6_recitation.py         # Audio recitation
│   ├── 7_audio_tajwid.py       # Recitation analysis (wav2vec2)
│   └── 8_reflection.py         # Quranic reflection (RAG)
├── utils/
│   ├── islamic_qa.py           # Q&A business logic
│   └── reflection_engine.py    # Vector search, LLM reflection, guardrails
├── database.py                 # SQLite platform database
├── auth.py                     # Authentication
├── app.py                      # Main Streamlit app
└── requirements.txt
```

## Training Models

### Train Tokenizer
```bash
python scripts/train_tokenizer.py
```

### Train GPT-2
```bash
python scripts/train_gpt2.py
```

### Train Llama
```bash
python scripts/train_llama.py
```

## Default Admin Credentials
- Username: `admin`
- Password: `admin123`

**IMPORTANT**: Change these in production!
