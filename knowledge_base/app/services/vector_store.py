"""
Vector Store Service
Builds and queries FAISS indexes for semantic document retrieval.

Each category (admission / alumni) gets its own FAISS flat-IP index.
Documents are embedded with sentence-transformers and stored alongside
the raw text so we can return full content on retrieval.
"""

from __future__ import annotations

import json
import logging
import os
import pickle
from typing import Dict, List, Optional, Tuple

import numpy as np

from app.config.settings import settings
from app.utils.exceptions import VectorStoreException

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Optional heavy imports — degrade gracefully so the service can still start
# even if the packages are not yet installed (the first startup will rebuild).
# ---------------------------------------------------------------------------
try:
    import faiss  # type: ignore
    FAISS_AVAILABLE = True
except ImportError:
    FAISS_AVAILABLE = False
    logger.warning("faiss-cpu not installed — vector search disabled, falling back to keyword search")

try:
    from sentence_transformers import SentenceTransformer  # type: ignore
    ST_AVAILABLE = True
except ImportError:
    ST_AVAILABLE = False
    logger.warning("sentence-transformers not installed — vector search disabled")


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _cosine_to_confidence(distances: np.ndarray) -> np.ndarray:
    """
    Convert FAISS inner-product scores (cosine similarity when vectors are
    L2-normalised) to a 0-1 confidence.  Values are already in [-1, 1] for
    normalised embeddings; we map to [0, 1].
    """
    return (distances + 1.0) / 2.0


# ---------------------------------------------------------------------------
# VectorStore
# ---------------------------------------------------------------------------

class VectorStore:
    """
    FAISS-backed semantic retrieval for a single document category.

    Layout on disk (under VECTOR_STORE_DIR/<category>/):
        index.faiss   – FAISS IndexFlatIP (inner product on L2-norm vectors)
        docs.pkl      – list of document dicts parallel to the index rows
    """

    def __init__(self, category: str):
        self.category = category
        self._store_dir = os.path.join(settings.VECTOR_STORE_DIR, category)
        self._index_path = os.path.join(self._store_dir, "index.faiss")
        self._docs_path = os.path.join(self._store_dir, "docs.pkl")

        self._index: Optional[object] = None   # faiss.IndexFlatIP | None
        self._documents: List[Dict] = []
        self._model: Optional[object] = None   # SentenceTransformer | None

        os.makedirs(self._store_dir, exist_ok=True)

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def load_model(self) -> None:
        """Load the sentence-transformer model (call once at startup)."""
        if not ST_AVAILABLE:
            return
        if self._model is None:
            logger.info(f"Loading embedding model '{settings.EMBEDDING_MODEL}' …")
            self._model = SentenceTransformer(settings.EMBEDDING_MODEL)
            logger.info("Embedding model loaded.")

    def build_index(self, documents: List[Dict]) -> None:
        """
        Embed *documents* and (re)build the FAISS index from scratch.

        Each document dict must have at least: id, title, content, keywords.
        Additional fields are stored as-is and returned during search.
        """
        if not FAISS_AVAILABLE or not ST_AVAILABLE or self._model is None:
            logger.warning(f"[{self.category}] Skipping FAISS index build — dependencies missing.")
            self._documents = documents
            return

        texts = [
            f"{doc.get('title', '')}. {doc.get('content', '')} {' '.join(doc.get('keywords', []))}"
            for doc in documents
        ]

        logger.info(f"[{self.category}] Embedding {len(texts)} documents …")
        embeddings = self._model.encode(texts, normalize_embeddings=True, show_progress_bar=False)
        embeddings = np.array(embeddings, dtype="float32")

        index = faiss.IndexFlatIP(settings.VECTOR_DIMENSION)
        index.add(embeddings)

        self._index = index
        self._documents = documents

        self._save()
        logger.info(f"[{self.category}] FAISS index built with {index.ntotal} vectors and saved.")

    def load_index(self) -> bool:
        """Load a previously saved index from disk.  Returns True on success."""
        if not FAISS_AVAILABLE:
            return False
        if not os.path.exists(self._index_path) or not os.path.exists(self._docs_path):
            return False
        try:
            self._index = faiss.read_index(self._index_path)
            with open(self._docs_path, "rb") as f:
                self._documents = pickle.load(f)
            logger.info(f"[{self.category}] Loaded FAISS index ({self._index.ntotal} vectors).")
            return True
        except Exception as exc:
            logger.error(f"[{self.category}] Failed to load FAISS index: {exc}")
            return False

    def search(self, query: str, top_k: int = 5) -> List[Tuple[Dict, float]]:
        """
        Return up to *top_k* (document, confidence) tuples for *query*.

        Falls back to keyword search when FAISS is unavailable.
        """
        if not self._documents:
            return []

        if FAISS_AVAILABLE and ST_AVAILABLE and self._model is not None and self._index is not None:
            return self._faiss_search(query, top_k)

        # Keyword fallback
        return self._keyword_search(query, top_k)

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _faiss_search(self, query: str, top_k: int) -> List[Tuple[Dict, float]]:
        q_vec = self._model.encode([query], normalize_embeddings=True)
        q_vec = np.array(q_vec, dtype="float32")

        k = min(top_k, len(self._documents))
        distances, indices = self._index.search(q_vec, k)

        confidences = _cosine_to_confidence(distances[0])
        results = []
        for idx, conf in zip(indices[0], confidences):
            if idx < 0:
                continue
            if conf < settings.SIMILARITY_THRESHOLD:
                continue
            results.append((self._documents[idx], float(conf)))

        return results

    def _keyword_search(self, query: str, top_k: int) -> List[Tuple[Dict, float]]:
        """Simple token-overlap keyword search used as fallback."""
        query_tokens = set(query.lower().split())
        scored = []
        for doc in self._documents:
            text = f"{doc.get('title','')} {doc.get('content','')} {' '.join(doc.get('keywords',[]))}".lower()
            doc_tokens = set(text.split())
            overlap = len(query_tokens & doc_tokens)
            if overlap > 0:
                score = overlap / max(len(query_tokens), 1)
                scored.append((doc, min(score, 0.90)))  # cap keyword confidence

        scored.sort(key=lambda x: x[1], reverse=True)
        return scored[:top_k]

    def _save(self) -> None:
        faiss.write_index(self._index, self._index_path)
        with open(self._docs_path, "wb") as f:
            pickle.dump(self._documents, f)


# ---------------------------------------------------------------------------
# VectorStoreManager — owns one VectorStore per category
# ---------------------------------------------------------------------------

class VectorStoreManager:
    """
    Singleton manager that owns the per-category VectorStore instances and
    orchestrates loading / rebuilding at startup.
    """

    CATEGORIES = ["admission", "alumni"]

    def __init__(self):
        self._stores: Dict[str, VectorStore] = {}

    def initialize(self) -> None:
        """
        Called once at application startup.
        Attempts to load persisted indexes; rebuilds from JSON data if missing.
        """
        for category in self.CATEGORIES:
            store = VectorStore(category)
            store.load_model()

            loaded = store.load_index()
            if not loaded:
                logger.info(f"No persisted index for '{category}'. Building from data files …")
                docs = self._load_documents(category)
                if docs:
                    store.build_index(docs)
                else:
                    logger.warning(f"No documents found for category '{category}'.")

            self._stores[category] = store

    def search(
        self,
        query: str,
        category: str,
        top_k: Optional[int] = None,
    ) -> List[Tuple[Dict, float]]:
        """Search documents in *category* for *query*."""
        store = self._stores.get(category)
        if store is None:
            raise VectorStoreException(f"Unknown category: {category}")
        k = top_k or settings.TOP_K_RESULTS
        return store.search(query, top_k=k)

    def rebuild(self, category: str) -> None:
        """Force-rebuild the index for *category* from JSON data."""
        store = self._stores.get(category)
        if store is None:
            raise VectorStoreException(f"Unknown category: {category}")
        docs = self._load_documents(category)
        store.build_index(docs)

    def get_all_documents(self, category: str) -> List[Dict]:
        store = self._stores.get(category)
        if store is None:
            return []
        return store._documents

    # ------------------------------------------------------------------
    # Private helpers
    # ------------------------------------------------------------------

    def _load_documents(self, category: str) -> List[Dict]:
        """Load knowledge documents from JSON data files."""
        data_dir = os.path.join(settings.DATA_DIR, category)
        documents: List[Dict] = []

        kb_file = os.path.join(data_dir, "knowledge_documents.json")
        if os.path.exists(kb_file):
            with open(kb_file, "r", encoding="utf-8") as f:
                documents.extend(json.load(f))
            logger.info(f"Loaded {len(documents)} documents from {kb_file}")
        else:
            logger.warning(f"Knowledge document file not found: {kb_file}")

        return documents


# Global singleton
vector_store_manager = VectorStoreManager()
