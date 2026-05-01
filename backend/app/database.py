import sqlite3
from typing import List, Dict, Optional
import json
from datetime import datetime

class Database:
    def __init__(self, db_path: str = "data/loomin.db"):
        self.db_path = db_path
        self.conn = None
    
    def init_db(self):
        """Initialize database tables"""
        import os
        os.makedirs("data", exist_ok=True)
        
        self.conn = sqlite3.connect(self.db_path, check_same_thread=False)
        cursor = self.conn.cursor()
        
        # Documents table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS documents (
                id TEXT PRIMARY KEY,
                filename TEXT NOT NULL,
                content TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Chat history table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS chat_history (
                id TEXT PRIMARY KEY,
                message TEXT NOT NULL,
                response TEXT NOT NULL,
                model TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Document versions table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS document_versions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                document_id TEXT NOT NULL,
                version INTEGER NOT NULL,
                content TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        self.conn.commit()
    
    def save_document(self, doc_id: str, filename: str, content: str):
        """Save a document"""
        cursor = self.conn.cursor()
        cursor.execute(
            "INSERT INTO documents (id, filename, content) VALUES (?, ?, ?)",
            (doc_id, filename, content)
        )
        self.conn.commit()
    
    def get_all_documents(self) -> List[Dict]:
        """Get all documents"""
        cursor = self.conn.cursor()
        cursor.execute("SELECT id, filename, created_at FROM documents")
        rows = cursor.fetchall()
        
        return [
            {
                "id": row[0],
                "filename": row[1],
                "created_at": row[2]
            }
            for row in rows
        ]
    
    def get_document(self, doc_id: str) -> Optional[Dict]:
        """Get a specific document"""
        cursor = self.conn.cursor()
        cursor.execute(
            "SELECT id, filename, content, created_at FROM documents WHERE id = ?",
            (doc_id,)
        )
        row = cursor.fetchone()
        
        if row:
            return {
                "id": row[0],
                "filename": row[1],
                "content": row[2],
                "created_at": row[3]
            }
        return None
    
    def delete_document(self, doc_id: str):
        """Delete a document"""
        cursor = self.conn.cursor()
        cursor.execute("DELETE FROM documents WHERE id = ?", (doc_id,))
        self.conn.commit()
    
    def save_chat_message(self, msg_id: str, message: str, response: str, model: str):
        """Save a chat message"""
        cursor = self.conn.cursor()
        cursor.execute(
            "INSERT INTO chat_history (id, message, response, model) VALUES (?, ?, ?, ?)",
            (msg_id, message, response, model)
        )
        self.conn.commit()
    
    def get_chat_history(self, limit: int = 50) -> List[Dict]:
        """Get chat history"""
        cursor = self.conn.cursor()
        cursor.execute(
            "SELECT id, message, response, model, created_at FROM chat_history ORDER BY created_at DESC LIMIT ?",
            (limit,)
        )
        rows = cursor.fetchall()
        
        return [
            {
                "id": row[0],
                "message": row[1],
                "response": row[2],
                "model": row[3],
                "created_at": row[4]
            }
            for row in rows
        ]
    
    def save_document_version(self, doc_id: str, version: int, content: str):
        """Save a document version"""
        cursor = self.conn.cursor()
        cursor.execute(
            "INSERT INTO document_versions (document_id, version, content) VALUES (?, ?, ?)",
            (doc_id, version, content)
        )
        self.conn.commit()
    
    def is_connected(self) -> bool:
        """Check if database is connected"""
        return self.conn is not None
