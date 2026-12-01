import json
import logging
from contextlib import asynccontextmanager
from pathlib import Path

import uvicorn
from fastapi import FastAPI
from fastapi.responses import StreamingResponse
from fastapi.staticfiles import StaticFiles
from openai import OpenAIError

from app.answer import UNAVAILABLE, llm_answer, stream_llm_answer
from app.config import settings
from app.indexer import build_index
from app.retriever import HybridRetriever
from app.schemas import AskRequest, AskResponse, Source, TokenUsage

retriever: HybridRetriever | None = None
logger = logging.getLogger(__name__)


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


def _conversational_response(question: str) -> AskResponse | None:
    conversational = question.strip().lower()
    greetings = {"hi", "hello", "hey", "good morning", "good afternoon", "good evening", "how are you", "how's it going", "what's up", "greetings", "salutations", "yo", "hiya", "sup"}
    if conversational in greetings:
        return AskResponse(
            answer="Hello! I'm the HR Policy Assistant. I can answer questions about company HR policies such as leave, benefits, code of conduct, and remote work. What would you like to know?",
            sources=[],
            policy_found=True,
        )

    if conversational.startswith(("what can you do", "who are you", "what is your purpose")):
        return AskResponse(
            answer="I answer questions using the indexed company HR policy documents, including leave, benefits, conduct, performance, and remote work policies.",
            sources=[],
            policy_found=True,
        )

    return None


def _relevant_evidence(question: str) -> list[dict]:
    if retriever is None:
        return []

    evidence = retriever.search(question)
    conversational = question.strip().lower()
    leave_terms = {"leave", "leaves", "sick", "casual", "annual", "maternity", "paternity", "absence", "holiday", "holidays"}
    leave_query = bool(set(conversational.replace("-", " ").split()) & leave_terms)

    return [
        item for item in evidence
        if (item["vector_score"] >= settings.similarity_threshold or item["bm25_score"] > (0.35 if leave_query else 0.5))
        and (not leave_query or item["metadata"]["filename"] == "01_leave_policy.pdf")
    ]


def _sources_for(evidence: list[dict]) -> list[Source]:
    return [
        Source(
            title=item["metadata"].get("title", "HR Policy"),
            filename=item["metadata"]["filename"],
            page=item["metadata"]["page"],
            section=item["metadata"]["section"],
        )
        for item in evidence[:5]
    ]


def _sse_event(event: dict) -> str:
    return f"data: {json.dumps(event, ensure_ascii=False)}\n\n"


@app.post("/api/ask", response_model=AskResponse)
def ask(request: AskRequest):
    conversational_response = _conversational_response(request.question)
    if conversational_response is not None:
        return conversational_response

    relevant = _relevant_evidence(request.question)
    if not relevant:
        return AskResponse(answer=UNAVAILABLE, sources=[], policy_found=False)

    answer, usage = llm_answer(request.question, relevant)
    return AskResponse(answer=answer, sources=_sources_for(relevant), policy_found=True, usage=TokenUsage(**usage))


@app.post("/api/ask/stream")
def ask_stream(request: AskRequest):
    def generate_events():
        conversational_response = _conversational_response(request.question)
        if conversational_response is not None:
            response = conversational_response
            yield _sse_event({
                "type": "metadata",
                "sources": [],
                "policy_found": response.policy_found,
            })
            yield _sse_event({"type": "token", "text": response.answer})
            yield _sse_event({"type": "usage", "usage": response.usage.model_dump()})
            yield _sse_event({"type": "done"})
            return

        relevant = _relevant_evidence(request.question)
        if not relevant:
            yield _sse_event({"type": "metadata", "sources": [], "policy_found": False})
            yield _sse_event({"type": "token", "text": UNAVAILABLE})
            yield _sse_event({"type": "usage", "usage": {"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0}})
            yield _sse_event({"type": "done"})
            return

        sources = _sources_for(relevant)
        yield _sse_event({
            "type": "metadata",
            "sources": [source.model_dump() for source in sources],
            "policy_found": True,
        })
        try:
            yield from (_sse_event(event) for event in stream_llm_answer(request.question, relevant))
        except OpenAIError:
            logger.exception("Streaming answer generation failed")
            yield _sse_event({"type": "error", "message": "The answer service failed. Please try again."})
            return
        yield _sse_event({"type": "done"})

    return StreamingResponse(
        generate_events(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )


@app.post("/api/reindex")
def reindex():
    global retriever
    result = build_index()
    retriever = HybridRetriever()
    return {"status": "ok", **result}


app.mount("/", StaticFiles(directory="static", html=True), name="frontend")


if __name__ == "__main__":
    uvicorn.run("app.main:app", host=settings.app_host, port=settings.app_port, reload=False)
