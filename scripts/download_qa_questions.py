"""
Download Quran/Islamic Q&A datasets and extract questions only.
This creates a questions-only dataset for future answer generation.
"""
import os
import json
import pandas as pd
from datasets import load_dataset

def download_islamqa_questions():
    """Download IslamQA dataset from Hugging Face and extract questions."""
    print("Downloading IslamQA dataset from Hugging Face...")
    
    try:
        # Load dataset from Hugging Face
        dataset = load_dataset("minhalvp/islamqa", split="train")
        
        # Extract questions
        questions = []
        print(f"Processing {len(dataset)} items from IslamQA...")
        
        for idx, item in enumerate(dataset):
            # The dataset structure may vary, try different field names
            question_text = None
            if 'question' in item:
                question_text = item['question']
            elif 'Question' in item:
                question_text = item['Question']
            elif 'text' in item:
                question_text = item['text']
            
            if question_text and isinstance(question_text, str) and len(question_text.strip()) > 0:
                questions.append({
                    'id': len(questions) + 1,
                    'question': question_text.strip(),
                    'category': item.get('category', item.get('Category', 'general')),
                    'source': 'islamqa'
                })
        
        print(f"Extracted {len(questions)} questions from IslamQA")
        return questions
    except Exception as e:
        print(f"Error downloading IslamQA: {e}")
        import traceback
        traceback.print_exc()
        return []

def download_qrqa_questions():
    """Download QRQA (Quranic Reasoning QA) from Kaggle if available."""
    print("Attempting to download QRQA dataset...")
    
    try:
        # This would require Kaggle API setup
        # For now, we'll return empty and user can manually add
        print("QRQA requires manual download from Kaggle.")
        print("Visit: https://www.kaggle.com/datasets (search for 'quranic reasoning')")
        return []
    except Exception as e:
        print(f"Error: {e}")
        return []

def create_custom_quran_questions():
    """Generate common Quran-related questions."""
    questions = [
        {'id': 1, 'question': 'ما هي أول سورة في القرآن؟', 'category': 'structure', 'source': 'custom'},
        {'id': 2, 'question': 'كم عدد سور القرآن الكريم؟', 'category': 'structure', 'source': 'custom'},
        {'id': 3, 'question': 'ما هي أطول سورة في القرآن؟', 'category': 'structure', 'source': 'custom'},
        {'id': 4, 'question': 'كم عدد آيات سورة البقرة؟', 'category': 'structure', 'source': 'custom'},
        {'id': 5, 'question': 'ما هي السورة التي تسمى قلب القرآن؟', 'category': 'names', 'source': 'custom'},
        {'id': 6, 'question': 'في أي سورة ذكرت قصة يوسف؟', 'category': 'stories', 'source': 'custom'},
        {'id': 7, 'question': 'ما هي السورة التي لا تبدأ بالبسملة؟', 'category': 'structure', 'source': 'custom'},
        {'id': 8, 'question': 'كم مرة ذكر اسم محمد في القرآن؟', 'category': 'statistics', 'source': 'custom'},
        {'id': 9, 'question': 'ما هي أقصر سورة في القرآن؟', 'category': 'structure', 'source': 'custom'},
        {'id': 10, 'question': 'في أي سورة ذكرت قصة أصحاب الكهف؟', 'category': 'stories', 'source': 'custom'},
    ]
    return questions

def save_questions_dataset(questions, output_path):
    """Save questions to JSON and CSV formats."""
    # Create output directory
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    
    # Save as JSON
    json_path = output_path.replace('.csv', '.json')
    with open(json_path, 'w', encoding='utf-8') as f:
        json.dump(questions, f, ensure_ascii=False, indent=2)
    
    # Save as CSV
    df = pd.DataFrame(questions)
    df.to_csv(output_path, index=False, encoding='utf-8')
    
    print(f"Saved {len(questions)} questions to:")
    print(f"  - {json_path}")
    print(f"  - {output_path}")

if __name__ == "__main__":
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    output_file = os.path.join(base_dir, 'data', 'quran_questions.csv')
    
    all_questions = []
    
    # 1. Custom Quran questions
    print("Adding custom Quran questions...")
    custom_q = create_custom_quran_questions()
    all_questions.extend(custom_q)
    
    # 2. IslamQA questions
    islamqa_q = download_islamqa_questions()
    all_questions.extend(islamqa_q)
    
    # 3. QRQA (manual for now)
    qrqa_q = download_qrqa_questions()
    all_questions.extend(qrqa_q)
    
    # Save
    save_questions_dataset(all_questions, output_file)
    
    print(f"\nTotal questions collected: {len(all_questions)}")
    print("\nBreakdown by source:")
    sources = {}
    for q in all_questions:
        source = q.get('source', 'unknown')
        sources[source] = sources.get(source, 0) + 1
    for source, count in sources.items():
        print(f"  {source}: {count}")
