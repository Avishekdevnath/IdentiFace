import sqlite3
import json
from typing import List, Optional
import numpy as np
from datetime import datetime
from .schema import Person, Embedding
from ..config.settings import DB_PATH

class FaceRecognitionRepository:
    def __init__(self, db_path: str = DB_PATH):
        self.db_path = db_path
        self._init_db()

    def _init_db(self):
        with sqlite3.connect(self.db_path) as conn:
            conn.execute('''
                CREATE TABLE IF NOT EXISTS persons (
                    id TEXT PRIMARY KEY,
                    name TEXT NOT NULL,
                    age INTEGER,
                    occupation TEXT,
                    created_at TEXT NOT NULL
                )
            ''')
            conn.execute('''
                CREATE TABLE IF NOT EXISTS embeddings (
                    id INTEGER PRIMARY KEY,
                    person_id TEXT NOT NULL,
                    vector TEXT NOT NULL,
                    pose TEXT,
                    created_at TEXT NOT NULL,
                    FOREIGN KEY (person_id) REFERENCES persons (id)
                )
            ''')
            # Add pose column if migrating from older schema
            cursor = conn.execute("PRAGMA table_info(embeddings)")
            columns = [row[1] for row in cursor.fetchall()]
            if "pose" not in columns:
                conn.execute("ALTER TABLE embeddings ADD COLUMN pose TEXT")
            conn.commit()

    def save_person(self, person: Person) -> None:
        with sqlite3.connect(self.db_path) as conn:
            conn.execute('''
                INSERT OR REPLACE INTO persons (id, name, age, occupation, created_at)
                VALUES (?, ?, ?, ?, ?)
            ''', (
                person.id,
                person.name,
                person.age,
                person.occupation,
                person.created_at.isoformat()
            ))
            conn.commit()

    def save_embedding(self, embedding: Embedding) -> None:
        with sqlite3.connect(self.db_path) as conn:
            conn.execute('''
                INSERT INTO embeddings (person_id, vector, pose, created_at)
                VALUES (?, ?, ?, ?)
            ''', (
                embedding.person_id,
                json.dumps(embedding.vector),
                embedding.pose,
                embedding.created_at.isoformat()
            ))
            conn.commit()

    def get_person(self, person_id: str) -> Optional[Person]:
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute('''
                SELECT id, name, age, occupation, created_at FROM persons WHERE id = ?
            ''', (person_id,))
            row = cursor.fetchone()

        if row:
            return Person(
                id=row[0],
                name=row[1],
                age=row[2],
                occupation=row[3],
                created_at=datetime.fromisoformat(row[4])
            )
        return None

    def get_all_embeddings(self) -> List[tuple]:
        """Returns list of (person_id, embedding_vector)"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute('''
                SELECT person_id, vector FROM embeddings
            ''')
            rows = cursor.fetchall()

        embeddings = []
        for person_id, vector_json in rows:
            vector = json.loads(vector_json)
            embeddings.append((person_id, vector))

        return embeddings

    def get_embeddings_for_person(self, person_id: str) -> List[np.ndarray]:
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute('''
                SELECT vector FROM embeddings WHERE person_id = ?
            ''', (person_id,))
            rows = cursor.fetchall()

        embeddings = []
        for (vector_json,) in rows:
            vector = json.loads(vector_json)
            embeddings.append(np.array(vector))

        return embeddings

    def delete_person(self, person_id: str) -> None:
        with sqlite3.connect(self.db_path) as conn:
            conn.execute('DELETE FROM embeddings WHERE person_id = ?', (person_id,))
            conn.execute('DELETE FROM persons WHERE id = ?', (person_id,))
            conn.commit()

    def get_all_persons(self) -> List[Person]:
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute('''
                SELECT id, name, age, occupation, created_at FROM persons
            ''')
            rows = cursor.fetchall()

        persons = []
        for row in rows:
            persons.append(Person(
                id=row[0],
                name=row[1],
                age=row[2],
                occupation=row[3],
                created_at=datetime.fromisoformat(row[4])
            ))
        return persons
