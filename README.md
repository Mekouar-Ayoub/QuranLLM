# Quran Study Platform

A comprehensive, multilingual platform for Quran study with LLM-powered features.

## Features

1. **LLM Text Generation**: GPT-2 and Llama models trained on Quran
2. **Q&A System**: Community questions with moderated answers
3. **Tadabur** (تدبر): Word-by-word definitions
4. **Tartil** (ترتيل): Search all occurrences of words/phrases
5. **Tajwid** (تجويد): Numerical analysis of Arabic letters
6. **Translations**: Browse and contribute translations

## Setup

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Install MongoDB

**Option A: MongoDB Community (Local)**
1. Download from [mongodb.com/try/download/community](https://www.mongodb.com/try/download/community)
2. Install and start the MongoDB service
3. Default connection: `mongodb://localhost:27017/`

**Option B: MongoDB Atlas (Cloud - Free Tier)**
1. Create account at [mongodb.com/cloud/atlas](https://www.mongodb.com/cloud/atlas)
2. Create a free cluster
3. Get connection string and set environment variable:
   ```bash
   set MONGO_URI=mongodb+srv://username:password@cluster.mongodb.net/
   ```

### 3. Populate Database
```bash
python scripts/populate_db.py
```

### 4. Run the Application
```bash
streamlit run app.py
```

## Project Structure

```
QuranLLM/
├── data/
│   ├── quran.json              # Full Quran text
│   ├── quran_corpus.txt        # Plain text for training
│   └── quran_questions.csv     # Q&A dataset
├── models/
│   ├── quran_tokenizer/        # Trained tokenizer
│   ├── gpt2_quran/             # Trained GPT-2 model
│   └── llama_quran/            # Trained Llama model
├── scripts/
│   ├── train_tokenizer.py      # Train BPE tokenizer
│   ├── train_gpt2.py           # Train GPT-2
│   ├── train_llama.py          # Train Llama
│   ├── download_qa_questions.py # Download Q&A dataset
│   └── populate_db.py          # Populate MongoDB
├── pages/
│   ├── 1_qa_system.py          # Q&A interface
│   ├── 2_tadabur.py            # Definitions
│   ├── 3_tartil.py             # Search
│   ├── 4_tajwid.py             # Numerical analysis
│   └── 5_translations.py       # Translation browser
├── database.py                 # MongoDB models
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
