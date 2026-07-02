"""
Populate SQLite database with questions from the CSV dataset
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pandas as pd
from database import db


def populate_questions():
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    csv_path = os.path.join(base_dir, "data", "quran_questions.csv")

    df = pd.read_csv(csv_path)
    db.clear_questions()
    questions = df.to_dict("records")
    if questions:
        db.bulk_insert_questions(questions)
        print(f"Inserted {len(questions)} questions into the database")
    else:
        print("No questions to insert")


if __name__ == "__main__":
    populate_questions()
