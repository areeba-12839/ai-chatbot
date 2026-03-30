import json
import os

import faiss
import numpy as np

from ai.config import FAISS_INDEX_DIR


class VectorStore:
    """FAISS vector store with disk persistence and similarity scoring."""

    def __init__(self):
        self.index: faiss.IndexFlatIP | None = None
        self.chunks: list[str] = []

    def build(self, chunks: list[str], embeddings: np.ndarray):
        dimension = embeddings.shape[1]
        faiss.normalize_L2(embeddings)
        self.index = faiss.IndexFlatIP(dimension)
        self.index.add(embeddings)
        self.chunks = chunks
        self._save_to_disk()

    def search(
        self, query_embedding: np.ndarray, top_k: int = 5, threshold: float = 0.3
    ) -> list[tuple[str, float]]:
        """Return chunks with similarity >= threshold, up to top_k results."""
        if self.index is None or not self.chunks:
            return []

        faiss.normalize_L2(query_embedding)
        k = min(top_k, len(self.chunks))
        scores, indices = self.index.search(query_embedding, k)

        results = []
        for score, idx in zip(scores[0], indices[0]):
            if idx < len(self.chunks) and float(score) >= threshold:
                results.append((self.chunks[idx], float(score)))
        return results

    def is_ready(self) -> bool:
        return self.index is not None and len(self.chunks) > 0

    def clear(self):
        self.index = None
        self.chunks = []
        self._delete_from_disk()

    def _save_to_disk(self):
        os.makedirs(FAISS_INDEX_DIR, exist_ok=True)
        if self.index is not None:
            faiss.write_index(self.index, os.path.join(FAISS_INDEX_DIR, "index.faiss"))
        with open(os.path.join(FAISS_INDEX_DIR, "chunks.json"), "w") as f:
            json.dump(self.chunks, f)

    def _load_from_disk(self) -> bool:
        index_path = os.path.join(FAISS_INDEX_DIR, "index.faiss")
        chunks_path = os.path.join(FAISS_INDEX_DIR, "chunks.json")
        if os.path.exists(index_path) and os.path.exists(chunks_path):
            self.index = faiss.read_index(index_path)
            with open(chunks_path) as f:
                self.chunks = json.load(f)
            return True
        return False

    def _delete_from_disk(self):
        for name in ("index.faiss", "chunks.json"):
            path = os.path.join(FAISS_INDEX_DIR, name)
            if os.path.exists(path):
                os.remove(path)


store = VectorStore()
store._load_from_disk()
