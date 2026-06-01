"""
Populate MongoDB with questions from the CSV dataset
"""
import pandas as pd
import os
from database import db

def populate_questions():
    """Load questions from CSV and insert into MongoDB"""
    base_dir = os.path.dirname(os.path.abspath(__file__))
    csv_path = os.path.join(base_dir, 'data', 'quran_questions.csv')
    
    # Read CSV
    df = pd.read_csv(csv_path)
    
    # Clear existing questions
    db.db.questions.delete_many({})
    
    # Insert questions
    questions = df.to_dict('records')
    if questions:
        db.db.questions.insert_many(questions)
        print(f"Inserted {len(questions)} questions into MongoDB")
    else:
        print("No questions to insert")

if __name__ == "__main__":
    populate_questions()
