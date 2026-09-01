from tokenizers import ByteLevelBPETokenizer
import os

def train_tokenizer(files, save_path, vocab_size=100000):
    """
    Trains a Byte-Level BPE tokenizer on the provided files.
    """
    # Initialize a tokenizer
    tokenizer = ByteLevelBPETokenizer()

    # Customize training
    tokenizer.train(files=files, vocab_size=vocab_size, min_frequency=2, special_tokens=[
        "<s>",
        "<pad>",
        "</s>",
        "<unk>",
        "<mask>",
    ])

    # Save files to disk
    if not os.path.exists(save_path):
        os.makedirs(save_path)
    
    tokenizer.save_model(save_path)
    print(f"Tokenizer saved to {save_path}")

if __name__ == "__main__":
    # Paths
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    data_file = os.path.join(base_dir, 'data', 'quran_corpus.txt')
    save_location = os.path.join(base_dir, 'models', 'quran_tokenizer')
    
    print(f"Training tokenizer on {data_file}...")
    train_tokenizer([data_file], save_location)
