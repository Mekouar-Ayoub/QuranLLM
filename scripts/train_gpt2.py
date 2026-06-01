import os
from transformers import GPT2Config, GPT2LMHeadModel, GPT2TokenizerFast, DataCollatorForLanguageModeling
from transformers import Trainer, TrainingArguments
from tokenizers import ByteLevelBPETokenizer
from torch.utils.data import Dataset

class QuranDataset(Dataset):
    def __init__(self, txt_file, tokenizer, block_size=128):
        self.examples = []
        with open(txt_file, "r", encoding="utf-8") as f:
            text = f.read()
        
        # Tokenize the entire text
        tokenized_text = tokenizer.encode(text)
        
        # Create examples of block_size
        for i in range(0, len(tokenized_text) - block_size + 1, block_size):
            self.examples.append(tokenized_text[i : i + block_size])

    def __len__(self):
        return len(self.examples)

    def __getitem__(self, i):
        return self.examples[i]

def train_gpt2():
    # Paths
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    data_file = os.path.join(base_dir, 'data', 'quran_corpus.txt')
    tokenizer_path = os.path.join(base_dir, 'models', 'quran_tokenizer')
    output_dir = os.path.join(base_dir, 'models', 'gpt2_quran')

    # 1. Load Tokenizer
    # We trained a ByteLevelBPETokenizer, so we load it into GPT2TokenizerFast
    try:
        tokenizer = GPT2TokenizerFast.from_pretrained(tokenizer_path)
    except:
        print("Tokenizer not found. Please run train_tokenizer.py first.")
        return

    tokenizer.add_special_tokens({
        "eos_token": "</s>",
        "bos_token": "<s>",
        "unk_token": "<unk>",
        "pad_token": "<pad>",
        "mask_token": "<mask>"
    })

    # 2. Configure Model
    # Small configuration for demo/local training
    config = GPT2Config(
        vocab_size=tokenizer.vocab_size,
        n_positions=512,
        n_ctx=512,
        n_embd=256,
        n_layer=4,
        n_head=4,
    )

    model = GPT2LMHeadModel(config)

    # 3. Prepare Dataset
    print("Loading dataset...")
    dataset = QuranDataset(data_file, tokenizer, block_size=128)
    
    data_collator = DataCollatorForLanguageModeling(
        tokenizer=tokenizer, mlm=False,
    )

    # 4. Training Arguments
    training_args = TrainingArguments(
        output_dir=output_dir,
        overwrite_output_dir=True,
        num_train_epochs=5,
        per_device_train_batch_size=8,
        save_steps=500,
        save_total_limit=2,
        prediction_loss_only=True,
        learning_rate=5e-4,
        remove_unused_columns=False
    )

    # 5. Initialize Trainer
    trainer = Trainer(
        model=model,
        args=training_args,
        data_collator=data_collator,
        train_dataset=dataset,
    )

    # 6. Train
    print("Starting training...")
    trainer.train()
    
    # 7. Save
    trainer.save_model(output_dir)
    tokenizer.save_pretrained(output_dir)
    print(f"Model saved to {output_dir}")

if __name__ == "__main__":
    train_gpt2()
