import os
from transformers import LlamaConfig, LlamaForCausalLM, LlamaTokenizerFast, DataCollatorForLanguageModeling
from transformers import Trainer, TrainingArguments
from torch.utils.data import Dataset
# Note: LlamaTokenizerFast usually requires the protobuf-based sentencepiece, 
# but here we will adapt our BPE tokenizer to work with LlamaForCausalLM 
# or use PreTrainedTokenizerFast.
from transformers import PreTrainedTokenizerFast

class QuranDataset(Dataset):
    def __init__(self, txt_file, tokenizer, block_size=128):
        self.examples = []
        with open(txt_file, "r", encoding="utf-8") as f:
            text = f.read()
        
        # Tokenize
        tokenized_text = tokenizer.encode(text)
        
        # Create examples
        for i in range(0, len(tokenized_text) - block_size + 1, block_size):
            self.examples.append(tokenized_text[i : i + block_size])

    def __len__(self):
        return len(self.examples)

    def __getitem__(self, i):
        return self.examples[i]

def train_llama():
    # Paths
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    data_file = os.path.join(base_dir, 'data', 'quran_corpus.txt')
    tokenizer_path = os.path.join(base_dir, 'models', 'quran_tokenizer')
    output_dir = os.path.join(base_dir, 'models', 'llama_quran')

    # 1. Load Tokenizer
    # Llama typically uses SentencePiece, but for "from scratch" with our BPE,
    # we can wrap it in PreTrainedTokenizerFast.
    try:
        tokenizer = PreTrainedTokenizerFast(
            tokenizer_file=os.path.join(tokenizer_path, "tokenizer.json"),
            bos_token="<s>",
            eos_token="</s>",
            unk_token="<unk>",
            pad_token="<pad>"
        )
    except:
        print("Tokenizer not found. Please run train_tokenizer.py first.")
        return

    # 2. Configure Model
    # "Nano" Llama configuration
    config = LlamaConfig(
        vocab_size=tokenizer.vocab_size,
        hidden_size=256,
        intermediate_size=512,
        num_hidden_layers=4,
        num_attention_heads=4,
        max_position_embeddings=512,
    )

    model = LlamaForCausalLM(config)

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
    train_llama()
