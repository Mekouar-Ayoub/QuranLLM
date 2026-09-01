import json
import os

def extract_text(json_path, output_path):
    """
    Extracts Arabic text from the Quran JSON file.
    Assumes the JSON structure is a list of chapters, each containing verses.
    """
    try:
        with open(json_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        with open(output_path, 'w', encoding='utf-8') as out:
            # The structure of risan/quran-json is typically a list of surahs
            # Each surah has a 'verses' list.
            # Let's handle both list of surahs or direct list of verses if structure varies,
            # but based on docs it's likely list of objects.
            
            # Check if data is a list (Surahs)
            if isinstance(data, list):
                for item in data:
                    # If it's a surah, it should have 'verses'
                    if 'verses' in item:
                        for verse in item['verses']:
                            # Verse object usually has 'text' or similar
                            if 'text' in verse:
                                out.write(verse['text'] + '\n')
                            elif isinstance(verse, str): # simple list of strings
                                out.write(verse + '\n')
                    # If the item itself looks like a verse (flat list)
                    elif 'text' in item:
                         out.write(item['text'] + '\n')
            
            print(f"Successfully extracted text to {output_path}")

    except Exception as e:
        print(f"Error extracting text: {e}")

if __name__ == "__main__":
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    json_file = os.path.join(base_dir, 'data', 'quran.json')
    output_file = os.path.join(base_dir, 'data', 'quran_corpus.txt')
    
    if os.path.exists(json_file):
        extract_text(json_file, output_file)
    else:
        print(f"JSON file not found at {json_file}")
