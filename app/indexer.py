import json
import pickle
from pathlib import Path

import faiss
import numpy as np
from rank_bm25 import BM25Okapi
from sentence_transformers import SentenceTransformer

from app.chunker import parse_pdfs
from app.config import settings


def tokenize(text: str) -> list[str]:
    import re
    return re.findall(r"[a-z0-9]+", text.lower())


def build_index() -> dict:
    policies_dir = Path(settings.policies_dir)
    index_dir = Path(settings.indexes_dir)
    index_dir.mkdir(parents=True, exist_ok=True)

    chunks = parse_pdfs(
        str(policies_dir),
        settings.chunk_target_chars,
        settings.chunk_overlap_ratio,
    )
    if not chunks:
        raise RuntimeError(f"No PDF policy files found in {policies_dir}")

    model = SentenceTransformer(settings.embedding_model)
    texts = [chunk["text"] for chunk in chunks]
    embeddings = model.encode(
        texts,
        batch_size=settings.embedding_batch_size,
        normalize_embeddings=True,
        show_progress_bar=False,
    ).astype("float32")

    index = faiss.IndexFlatIP(embeddings.shape[1])
    index.add(embeddings)
    faiss.write_index(index, str(index_dir / "policies.faiss"))

    metadata = [chunk["metadata"] for chunk in chunks]
    (index_dir / "chunks.json").write_text(
        json.dumps([{"text": chunk["text"], "metadata": chunk["metadata"]} for chunk in chunks], ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    bm25 = BM25Okapi([tokenize(text) for text in texts])
    with (index_dir / "bm25.pkl").open("wb") as handle:
        pickle.dump({"bm25": bm25, "texts": texts, "metadata": metadata}, handle)

    return {"documents": len(chunks), "pdfs": len(list(policies_dir.glob("*.pdf"))) }


if __name__ == "__main__":
    print(build_index())
