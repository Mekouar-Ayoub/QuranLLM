"""
Database layer for Quran Study Platform
Uses MongoDB for flexible schema and multilingual support
"""
from pymongo import MongoClient, ASCENDING, DESCENDING
from datetime import datetime
from typing import Optional, List, Dict
import os

# MongoDB connection
MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017/")
DB_NAME = "quran_platform"

class Database:
    def __init__(self):
        self.client = MongoClient(MONGO_URI)
        self.db = self.client[DB_NAME]
        self._create_indexes()
    
    def _create_indexes(self):
        """Create indexes for better query performance"""
        # Questions
        self.db.questions.create_index([("id", ASCENDING)])
        self.db.questions.create_index([("category", ASCENDING)])
        
        # Answers
        self.db.answers.create_index([("question_id", ASCENDING)])
        self.db.answers.create_index([("approved", ASCENDING)])
        self.db.answers.create_index([("is_admin", ASCENDING)])
        
        # Translations
        self.db.translations.create_index([("surah", ASCENDING), ("verse", ASCENDING)])
        self.db.translations.create_index([("language", ASCENDING)])
        self.db.translations.create_index([("approved", ASCENDING)])
        
        # Definitions
        self.db.definitions.create_index([("word", ASCENDING)])
        self.db.definitions.create_index([("language", ASCENDING)])
        self.db.definitions.create_index([("approved", ASCENDING)])
        
        # Users
        self.db.users.create_index([("username", ASCENDING)], unique=True)
        self.db.users.create_index([("email", ASCENDING)], unique=True)
    
    # Questions
    def get_all_questions(self, skip=0, limit=100):
        return list(self.db.questions.find().skip(skip).limit(limit))
    
    def get_question_by_id(self, question_id: int):
        return self.db.questions.find_one({"id": question_id})
    
    # Answers
    def add_answer(self, question_id: int, answer_text: str, user_id: str, is_admin: bool = False):
        answer = {
            "question_id": question_id,
            "answer": answer_text,
            "user_id": user_id,
            "is_admin": is_admin,
            "approved": is_admin,  # Auto-approve admin answers
            "created_at": datetime.utcnow(),
            "upvotes": 0
        }
        return self.db.answers.insert_one(answer)
    
    def get_answers_for_question(self, question_id: int, approved_only: bool = True):
        query = {"question_id": question_id}
        if approved_only:
            query["approved"] = True
        return list(self.db.answers.find(query).sort("is_admin", DESCENDING))
    
    def approve_answer(self, answer_id: str):
        from bson.objectid import ObjectId
        return self.db.answers.update_one(
            {"_id": ObjectId(answer_id)},
            {"$set": {"approved": True}}
        )
    
    def get_pending_answers(self):
        return list(self.db.answers.find({"approved": False}))
    
    # Translations
    def add_translation(self, surah: int, verse: int, language: str, text: str, user_id: str):
        translation = {
            "surah": surah,
            "verse": verse,
            "language": language,
            "text": text,
            "user_id": user_id,
            "approved": False,
            "created_at": datetime.utcnow()
        }
        return self.db.translations.insert_one(translation)
    
    def get_translations(self, surah: int, verse: int, language: Optional[str] = None, approved_only: bool = True):
        query = {"surah": surah, "verse": verse}
        if language:
            query["language"] = language
        if approved_only:
            query["approved"] = True
        return list(self.db.translations.find(query))
    
    def approve_translation(self, translation_id: str):
        from bson.objectid import ObjectId
        return self.db.translations.update_one(
            {"_id": ObjectId(translation_id)},
            {"$set": {"approved": True}}
        )
    
    # Definitions
    def add_definition(self, word: str, language: str, definition: str, user_id: str):
        definition_doc = {
            "word": word,
            "language": language,
            "definition": definition,
            "user_id": user_id,
            "approved": False,
            "created_at": datetime.utcnow()
        }
        return self.db.definitions.insert_one(definition_doc)
    
    def get_definitions(self, word: str, language: Optional[str] = None, approved_only: bool = True):
        query = {"word": word}
        if language:
            query["language"] = language
        if approved_only:
            query["approved"] = True
        return list(self.db.definitions.find(query))
    
    def approve_definition(self, definition_id: str):
        from bson.objectid import ObjectId
        return self.db.definitions.update_one(
            {"_id": ObjectId(definition_id)},
            {"$set": {"approved": True}}
        )
    
    # Users
    def create_user(self, username: str, email: str, hashed_password: str, role: str = "viewer"):
        user = {
            "username": username,
            "email": email,
            "hashed_password": hashed_password,
            "role": role,  # admin, contributor, viewer
            "created_at": datetime.utcnow()
        }
        return self.db.users.insert_one(user)
    
    def get_user_by_username(self, username: str):
        return self.db.users.find_one({"username": username})
    
    def get_user_by_email(self, email: str):
        return self.db.users.find_one({"email": email})
    
    # Tajwid mappings
    def get_tajwid_mapping(self):
        """Get the Arabic letter to number mapping"""
        mapping = self.db.tajwid_mappings.find_one({"type": "default"})
        if not mapping:
            # Create default mapping (Abjad numerals)
            default_mapping = {
                "type": "default",
                "name": "Abjad Numerals",
                "mappings": {
                    "ا": 1, "ب": 2, "ج": 3, "د": 4, "ه": 5, "و": 6, "ز": 7, "ح": 8, "ط": 9,
                    "ي": 10, "ك": 20, "ل": 30, "م": 40, "ن": 50, "س": 60, "ع": 70, "ف": 80, "ص": 90,
                    "ق": 100, "ر": 200, "ش": 300, "ت": 400, "ث": 500, "خ": 600, "ذ": 700, "ض": 800, "ظ": 900, "غ": 1000
                }
            }
            self.db.tajwid_mappings.insert_one(default_mapping)
            return default_mapping
        return mapping

# Singleton instance
db = Database()
