"""
Fine-tune GPT-2 on Islamic Q&A pairs from the database.
Format: <|context|>{retrieved_answer}<|question|>{question}<|answer|>{answer}<|endoftext|>
When no context, omits the context token.
Run: python scripts/train_gpt2_qa.py
Output: models/gpt2_islamic_qa/
"""

import os, sys, sqlite3, torch
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from transformers import (
    GPT2LMHeadModel, GPT2TokenizerFast,
    TrainingArguments, Trainer, DataCollatorForLanguageModeling,
)

BASE_DIR  = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH   = os.path.join(BASE_DIR, "quran_platform.db")
MODEL_OUT = os.path.join(BASE_DIR, "models", "gpt2_islamic_qa")

# ── Special tokens ──────────────────────────────────────────────────────────────
CTX = "<|context|>"    # precedes the retrieved Islamic context
BOS = "<|question|>"   # precedes the user question
SEP = "<|answer|>"     # precedes the model answer
EOS = "<|endoftext|>"  # end of sample


def load_qa_pairs():
    conn = sqlite3.connect(DB_PATH)
    rows = conn.execute("""
        SELECT q.question, a.answer
        FROM questions q
        JOIN answers a ON a.question_id = q.id
        WHERE a.user_id = 'system_fiqh'
        ORDER BY q.id
    """).fetchall()
    conn.close()
    return [(r[0].strip(), r[1].strip()) for r in rows]


def format_sample(question: str, answer: str) -> str:
    """
    Primary format: context = answer itself (self-supervised RAG conditioning).
    This teaches GPT-2: given this Islamic knowledge, answer this question.
    Short answers are used as context for longer answers, otherwise answer itself.
    """
    # Use first 200 chars of the answer as "retrieved context"
    context = answer[:200].rstrip()
    return f"{CTX}{context}{BOS}{question}{SEP}{answer}{EOS}"


def format_sample_no_ctx(question: str, answer: str) -> str:
    """Alternate format without context, so the model also learns to answer alone."""
    return f"{BOS}{question}{SEP}{answer}{EOS}"


class QADataset(torch.utils.data.Dataset):
    def __init__(self, encodings):
        self.encodings = encodings

    def __len__(self):
        return len(self.encodings["input_ids"])

    def __getitem__(self, idx):
        return {k: torch.tensor(v[idx]) for k, v in self.encodings.items()}


def main():
    pairs = load_qa_pairs()
    print(f"Loaded {len(pairs)} Q&A pairs from DB")
    if len(pairs) < 5:
        print("Not enough Q&A pairs. Run scripts/seed_answers.py first.")
        return

    # ── Tokenizer ────────────────────────────────────────────────────────────────
    print("Loading GPT-2 tokenizer...")
    tok = GPT2TokenizerFast.from_pretrained("gpt2")
    tok.add_special_tokens({"additional_special_tokens": [CTX, BOS, SEP]})
    tok.pad_token = tok.eos_token

    # ── Model ────────────────────────────────────────────────────────────────────
    print("Loading GPT-2 base model...")
    model = GPT2LMHeadModel.from_pretrained("gpt2")
    model.resize_token_embeddings(len(tok))

    # ── Dataset — two formats per sample ─────────────────────────────────────────
    # With context: teaches RAG-style answer reformulation
    # Without context: teaches baseline Q&A from memory
    texts = []
    for q, a in pairs:
        texts.append(format_sample(q, a))       # with context
        texts.append(format_sample_no_ctx(q, a)) # without context

    print(f"Training samples: {len(texts)} ({len(pairs)} pairs × 2 formats)")

    enc = tok(
        texts,
        truncation=True,
        max_length=384,       # longer to fit context + Q + A
        padding="max_length",
        return_tensors=None,
    )
    enc["labels"] = enc["input_ids"].copy()
    dataset = QADataset(enc)

    # ── Training ─────────────────────────────────────────────────────────────────
    use_gpu = torch.cuda.is_available()
    print(f"Training on {'GPU' if use_gpu else 'CPU'} ({len(texts)} samples)...")

    args = TrainingArguments(
        output_dir=MODEL_OUT,
        num_train_epochs=5,
        per_device_train_batch_size=1,
        gradient_accumulation_steps=8,   # effective batch = 8
        learning_rate=2e-5,
        warmup_ratio=0.1,
        weight_decay=0.01,
        lr_scheduler_type="cosine",
        logging_steps=20,
        save_strategy="epoch",
        save_total_limit=1,
        fp16=False,
        use_cpu=not use_gpu,
        dataloader_num_workers=0,
        optim="adafactor",
        report_to="none",
        max_grad_norm=1.0,
    )

    trainer = Trainer(
        model=model,
        args=args,
        train_dataset=dataset,
        data_collator=DataCollatorForLanguageModeling(tok, mlm=False),
    )

    trainer.train()

    print(f"\nSaving to {MODEL_OUT}...")
    model.save_pretrained(MODEL_OUT)
    tok.save_pretrained(MODEL_OUT)
    print("Done.")


if __name__ == "__main__":
    main()
