"""
Train a LLaMA-architecture model on Islamic Q&A pairs.
Uses GPT-2 tokenizer (50K vocab) instead of the original 661-token Arabic-only vocab,
so the model can generate English and French answers.
Run AFTER train_gpt2_qa.py completes.
Output: models/llama_quran/
"""

import os, sys, sqlite3, torch
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from transformers import (
    LlamaForCausalLM, LlamaConfig,
    GPT2TokenizerFast,
    TrainingArguments, Trainer, DataCollatorForLanguageModeling,
)

BASE_DIR  = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH   = os.path.join(BASE_DIR, "quran_platform.db")
MODEL_OUT = os.path.join(BASE_DIR, "models", "llama_quran")

# Special tokens (same as GPT-2 training for consistency)
CTX = "<|context|>"
BOS = "<|question|>"
SEP = "<|answer|>"
EOS = "<|endoftext|>"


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
    context = answer[:200].rstrip()
    return f"{CTX}{context}{BOS}{question}{SEP}{answer}{EOS}"


def format_sample_no_ctx(question: str, answer: str) -> str:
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
    print(f"Loaded {len(pairs)} Q&A pairs")
    if len(pairs) < 5:
        print("Not enough pairs. Run scripts/seed_answers.py first.")
        return

    # ── Tokenizer (GPT-2 — 50K English/French/Arabic vocab) ──────────────────────
    print("Loading GPT-2 tokenizer for LLaMA...")
    tok = GPT2TokenizerFast.from_pretrained("gpt2")
    tok.add_special_tokens({"additional_special_tokens": [CTX, BOS, SEP]})
    tok.pad_token = tok.eos_token
    vocab_size = len(tok)
    print(f"Vocab size: {vocab_size}")

    # ── LLaMA model config — small but capable ────────────────────────────────────
    config = LlamaConfig(
        vocab_size=vocab_size,
        hidden_size=512,
        intermediate_size=1024,
        num_hidden_layers=6,
        num_attention_heads=8,
        num_key_value_heads=8,
        max_position_embeddings=512,
        rms_norm_eps=1e-6,
        bos_token_id=tok.bos_token_id,
        eos_token_id=tok.eos_token_id,
        pad_token_id=tok.pad_token_id,
    )

    print(f"Building LLaMA model ({config.num_hidden_layers} layers, "
          f"hidden={config.hidden_size}, heads={config.num_attention_heads})...")
    model = LlamaForCausalLM(config)
    param_count = sum(p.numel() for p in model.parameters()) / 1e6
    print(f"Parameters: {param_count:.1f}M")

    # ── Dataset ───────────────────────────────────────────────────────────────────
    texts = []
    for q, a in pairs:
        texts.append(format_sample(q, a))
        texts.append(format_sample_no_ctx(q, a))

    print(f"Training samples: {len(texts)}")

    enc = tok(
        texts,
        truncation=True,
        max_length=384,
        padding="max_length",
        return_tensors=None,
    )
    enc["labels"] = enc["input_ids"].copy()
    dataset = QADataset(enc)

    # ── Training ──────────────────────────────────────────────────────────────────
    use_gpu = torch.cuda.is_available()
    print(f"Training on {'GPU' if use_gpu else 'CPU'}...")

    args = TrainingArguments(
        output_dir=MODEL_OUT,
        num_train_epochs=8,              # more epochs since training from scratch
        per_device_train_batch_size=1,
        gradient_accumulation_steps=8,
        learning_rate=3e-4,              # higher LR for training from scratch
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
