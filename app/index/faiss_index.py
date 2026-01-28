import faiss
import numpy as np
import os
from typing import List, Tuple, Optional
from ..config.settings import DATA_DIR

class FaceVectorIndex:
    """
    FAISS-based vector index for fast face embedding similarity search.
    Replaces linear scanning with sublinear search performance.
    """

    def __init__(self, dimension: int = 512, index_file: str = None):
        """
        Initialize FAISS index.

        Args:
            dimension: Embedding vector dimension (512 for FaceNet)
            index_file: Path to save/load index file
        """
        self.dimension = dimension
        self.index_file = index_file or os.path.join(DATA_DIR, 'faiss_index.idx')

        # Use IndexFlatIP for inner product (cosine similarity)
        # L2 normalized vectors give cosine similarity with inner product
        self.index = faiss.IndexFlatIP(dimension)

        # Store mapping from FAISS indices to person IDs
        self.id_mapping: List[str] = []

        # Load existing index if available
        self._load_index()

    def _load_index(self):
        """Load existing index from disk if available."""
        if os.path.exists(self.index_file):
            try:
                self.index = faiss.read_index(self.index_file)
                # Load ID mapping (would need to be stored separately)
                mapping_file = self.index_file + '.mapping'
                if os.path.exists(mapping_file):
                    with open(mapping_file, 'r') as f:
                        self.id_mapping = [line.strip() for line in f]
                print(f"Loaded FAISS index with {self.index.ntotal} vectors")
            except Exception as e:
                print(f"Could not load existing index: {e}")
                # Reset to empty index
                self.index = faiss.IndexFlatIP(self.dimension)
                self.id_mapping = []

    def _save_index(self):
        """Save index to disk."""
        try:
            faiss.write_index(self.index, self.index_file)
            # Save ID mapping
            mapping_file = self.index_file + '.mapping'
            with open(mapping_file, 'w') as f:
                for person_id in self.id_mapping:
                    f.write(f"{person_id}\n")
        except Exception as e:
            print(f"Could not save index: {e}")

    def add_embedding(self, person_id: str, embedding: List[float]):
        """
        Add a single embedding to the index.

        Args:
            person_id: Person identifier
            embedding: Embedding vector
        """
        # Convert to numpy array and ensure proper shape
        vector = np.array(embedding, dtype=np.float32).reshape(1, -1)

        # L2 normalize for cosine similarity
        faiss.normalize_L2(vector)

        # Add to index
        self.index.add(vector)
        self.id_mapping.append(person_id)

        # Save after each addition for persistence
        self._save_index()

    def add_embeddings_batch(self, embeddings_data: List[Tuple[str, List[float]]]):
        """
        Add multiple embeddings in batch for better performance.

        Args:
            embeddings_data: List of (person_id, embedding) tuples
        """
        if not embeddings_data:
            return

        # Extract vectors and IDs
        vectors = []
        person_ids = []

        for person_id, embedding in embeddings_data:
            vector = np.array(embedding, dtype=np.float32)
            vectors.append(vector)
            person_ids.append(person_id)

        # Convert to numpy array
        vectors = np.array(vectors)

        # L2 normalize
        faiss.normalize_L2(vectors)

        # Add batch to index
        self.index.add(vectors)
        self.id_mapping.extend(person_ids)

        # Save after batch addition
        self._save_index()

    def search(self, query_embedding: List[float], k: int = 5) -> List[Tuple[str, float]]:
        """
        Search for similar embeddings.

        Args:
            query_embedding: Query embedding vector
            k: Number of nearest neighbors to return

        Returns:
            List of (person_id, similarity_score) tuples
        """
        if self.index.ntotal == 0:
            return []

        # Convert query to numpy array
        query = np.array(query_embedding, dtype=np.float32).reshape(1, -1)

        # L2 normalize
        faiss.normalize_L2(query)

        # Search
        distances, indices = self.index.search(query, min(k, self.index.ntotal))

        # Convert to person IDs and similarity scores
        results = []
        for dist, idx in zip(distances[0], indices[0]):
            if idx < len(self.id_mapping):  # Valid index
                person_id = self.id_mapping[idx]
                similarity = float(dist)  # Inner product gives cosine similarity
                results.append((person_id, similarity))

        return results

    def rebuild_index(self, all_embeddings: List[Tuple[str, List[float]]]):
        """
        Rebuild entire index from scratch (for bulk updates).

        Args:
            all_embeddings: Complete list of (person_id, embedding) tuples
        """
        # Reset index
        self.index = faiss.IndexFlatIP(self.dimension)
        self.id_mapping = []

        if all_embeddings:
            self.add_embeddings_batch(all_embeddings)

    def get_stats(self) -> dict:
        """Get index statistics."""
        return {
            'total_vectors': self.index.ntotal,
            'dimension': self.dimension,
            'index_type': 'IndexFlatIP',
            'is_trained': self.index.is_trained
        }

    def clear_index(self):
        """Clear all data from index."""
        self.index = faiss.IndexFlatIP(self.dimension)
        self.id_mapping = []
        self._save_index()