import json
import pickle
from pathlib import Path

import faiss
import numpy as np
from sentence_transformers import SentenceTransformer

from app.config import settings
from app.indexer import tokenize


class HybridRetriever:
    def __init__(self):
        index_dir = Path(settings.indexes_dir)
        self.model = SentenceTransformer(settings.embedding_model)
        self.faiss_index = faiss.read_index(str(index_dir / "policies.faiss"))
        self.chunks = json.loads((index_dir / "chunks.json").read_text(encoding="utf-8"))
        with (index_dir / "bm25.pkl").open("rb") as handle:
            bm25_data = pickle.load(handle)
        self.bm25 = bm25_data["bm25"]

    def search(self, query: str) -> list[dict]:
        vector_query = self.model.encode([query], normalize_embeddings=True, show_progress_bar=False).astype("float32")
        vector_scores, vector_ids = self.faiss_index.search(vector_query, min(settings.vector_k, len(self.chunks)))

        keyword_scores = self.bm25.get_scores(tokenize(query))
        keyword_ids = np.argsort(keyword_scores)[::-1][:settings.keyword_k].tolist()

        rrf: dict[int, float] = {}
        for rank, index in enumerate(vector_ids[0]):
            if index >= 0:
                rrf[int(index)] = rrf.get(int(index), 0.0) + 1.0 / (60 + rank + 1)
        for rank, index in enumerate(keyword_ids):
            rrf[int(index)] = rrf.get(int(index), 0.0) + 1.0 / (60 + rank + 1)

        ranked = sorted(rrf.items(), key=lambda item: item[1], reverse=True)[:settings.retrieval_k]
        results = []
        if len(vector_ids[0]):
            score_by_id = {int(index): float(score) for index, score in zip(vector_ids[0], vector_scores[0])}
        else:
            score_by_id = {}

        for index, fusion_score in ranked:
            results.append({
                **self.chunks[index],
                "vector_score": score_by_id.get(index, 0.0),
                "fusion_score": fusion_score,
            })
        return results
