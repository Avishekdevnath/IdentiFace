import numpy as np
from typing import Optional
from ..storage.schema import MatchResult, Person
from ..storage.repository import FaceRecognitionRepository
from ..index.faiss_index import FaceVectorIndex
from ..config.settings import SIMILARITY_THRESHOLD

class FaceMatcher:
    def __init__(self, repository: FaceRecognitionRepository):
        self.repository = repository
        self.vector_index = FaceVectorIndex()
        # Ensure index reflects current DB on startup
        self.rebuild_index()

    def match(self, embedding: list) -> Optional[MatchResult]:
        """
        Match embedding against stored embeddings using FAISS.
        Returns MatchResult if match found, None otherwise.
        """
        # Use FAISS for fast similarity search
        results = self.vector_index.search(embedding, k=1)  # Get top 1 match

        if not results:
            return None

        person_id, similarity = results[0]

        if similarity >= SIMILARITY_THRESHOLD:
            person = self.repository.get_person(person_id)
            return MatchResult(
                person_id=person_id,
                confidence=similarity,
                person=person
            )

        return None

    def add_embedding(self, person_id: str, embedding: list):
        """
        Add embedding to FAISS index.
        Called when registering new faces.
        """
        self.vector_index.add_embedding(person_id, embedding)

    def rebuild_index(self):
        """
        Rebuild FAISS index from all stored embeddings.
        Useful for bulk updates or index corruption recovery.
        """
        all_embeddings = self.repository.get_all_embeddings()
        self.vector_index.rebuild_index(all_embeddings)
        print(f"Rebuilt FAISS index with {len(all_embeddings)} embeddings")
