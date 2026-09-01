import os
import sys
import traceback
import torch
from torch.optim import AdamW
from torch.utils.data import Dataset, DataLoader
from tokenizers import ByteLevelBPETokenizer
from transformers import LlamaConfig, LlamaForCausalLM


class QuranDataset(Dataset):
    def __init__(self, txt_file, tokenizer, block_size=128):
        self.examples = []
        with open(txt_file, "r", encoding="utf-8") as f:
            text = f.read()
        tokenized = tokenizer.encode(text).ids
        for i in range(0, len(tokenized) - block_size + 1, block_size):
            self.examples.append(tokenized[i: i + block_size])

    def __len__(self):
        return len(self.examples)

    def __getitem__(self, i):
        return torch.tensor(self.examples[i], dtype=torch.long)


def train_llama():
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    data_file = os.path.join(base_dir, "data", "quran_corpus.txt")
    tokenizer_path = os.path.join(base_dir, "models", "quran_tokenizer")
    output_dir = os.path.join(base_dir, "models", "llama_quran")

    print("Etape 1 : chargement du tokenizer...")
    vocab_file = os.path.join(tokenizer_path, "vocab.json")
    merges_file = os.path.join(tokenizer_path, "merges.txt")
    if not os.path.exists(vocab_file):
        print("ERREUR : lancez d'abord train_tokenizer.py")
        return

    tokenizer = ByteLevelBPETokenizer(vocab_file, merges_file)
    vocab_size = tokenizer.get_vocab_size()
    print(f"Tokenizer OK. Vocab: {vocab_size}")

    if vocab_size == 0:
        print("ERREUR : tokenizer vide. Relancez train_tokenizer.py")
        return

    print("Etape 2 : creation du modele Llama...")
    config = LlamaConfig(
        vocab_size=vocab_size,
        hidden_size=256,
        intermediate_size=512,
        num_hidden_layers=4,
        num_attention_heads=4,
        max_position_embeddings=512,
    )
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model = LlamaForCausalLM(config).to(device)
    print(f"Modele OK. Parametres: {model.num_parameters():,} | Device: {device}")

    print("Etape 3 : chargement du dataset...")
    dataset = QuranDataset(data_file, tokenizer, block_size=128)
    if len(dataset) == 0:
        print("ERREUR : dataset vide. Verifiez quran_corpus.txt")
        return
    dataloader = DataLoader(dataset, batch_size=8, shuffle=True)
    print(f"Dataset OK. Exemples: {len(dataset)} | Batches: {len(dataloader)}")

    print("Etape 4 : entrainement (5 epoques)...")
    optimizer = AdamW(model.parameters(), lr=5e-4)
    model.train()

    for epoch in range(5):
        total_loss = 0.0
        for step, batch in enumerate(dataloader):
            input_ids = batch.to(device)
            labels = input_ids.clone()

            outputs = model(input_ids=input_ids, labels=labels)
            loss = outputs.loss

            optimizer.zero_grad()
            loss.backward()
            optimizer.step()

            total_loss += loss.item()

            if step % 50 == 0:
                print(f"  Epoque {epoch+1}/5 | Batch {step}/{len(dataloader)} | Loss: {loss.item():.4f}")

        avg_loss = total_loss / len(dataloader)
        print(f"Epoque {epoch+1}/5 terminee. Loss moyenne: {avg_loss:.4f}")

    print("Etape 5 : sauvegarde...")
    os.makedirs(output_dir, exist_ok=True)
    model.save_pretrained(output_dir)
    tokenizer.save_model(output_dir)
    print(f"Modele sauvegarde dans : {output_dir}")


if __name__ == "__main__":
    try:
        train_llama()
    except Exception as e:
        print(f"\nERREUR : {e}")
        traceback.print_exc()
        sys.exit(1)
