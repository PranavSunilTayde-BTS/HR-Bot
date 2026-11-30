import json
import pickle
from pathlib import Path

import faiss
import hashlib
import numpy as np
from rank_bm25 import BM25Okapi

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

    texts = [chunk["text"] for chunk in chunks]
    embeddings = local_embeddings(texts)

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


def local_embeddings(texts: list[str], dimensions: int = 768) -> np.ndarray:
    embeddings = np.zeros((len(texts), dimensions), dtype="float32")
    for row, text in enumerate(texts):
        for token in tokenize(text):
            digest = hashlib.blake2b(token.encode("utf-8"), digest_size=8).digest()
            column = int.from_bytes(digest, "little") % dimensions
            embeddings[row, column] += 1.0
        norm = np.linalg.norm(embeddings[row])
        if norm:
            embeddings[row] /= norm
    return embeddings


if __name__ == "__main__":
    print(build_index())
