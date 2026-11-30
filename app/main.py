from contextlib import asynccontextmanager
from pathlib import Path

import uvicorn
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app.answer import UNAVAILABLE, llm_answer
from app.config import settings
from app.indexer import build_index
from app.retriever import HybridRetriever
from app.schemas import AskRequest, AskResponse, Source

retriever: HybridRetriever | None = None


@asynccontextmanager
async def lifespan(_: FastAPI):
    global retriever
    index_file = Path(settings.indexes_dir) / "policies.faiss"
    if index_file.exists():
        try:
            retriever = HybridRetriever()
        except Exception:
            retriever = None
    yield


app = FastAPI(title=settings.app_name, version="1.0.0", lifespan=lifespan)


@app.get("/api/health")
def health():
    return {"status": "ok", "index_loaded": retriever is not None}


@app.post("/api/ask", response_model=AskResponse)
def ask(request: AskRequest):
    if retriever is None:
        return AskResponse(answer=UNAVAILABLE, sources=[], policy_found=False)

    evidence = retriever.search(request.question)
    relevant = [item for item in evidence if item["vector_score"] >= settings.similarity_threshold]

    if not relevant:
        return AskResponse(answer=UNAVAILABLE, sources=[], policy_found=False)

    answer = llm_answer(request.question, relevant)
    sources = [
        Source(
            title=item["metadata"].get("title", "HR Policy"),
            filename=item["metadata"]["filename"],
            page=item["metadata"]["page"],
            section=item["metadata"]["section"],
        )
        for item in relevant[:5]
    ]
    return AskResponse(answer=answer, sources=sources, policy_found=True)


@app.post("/api/reindex")
def reindex():
    global retriever
    result = build_index()
    retriever = HybridRetriever()
    return {"status": "ok", **result}


app.mount("/", StaticFiles(directory="static", html=True), name="frontend")


if __name__ == "__main__":
    uvicorn.run("app.main:app", host=settings.app_host, port=settings.app_port, reload=False)
