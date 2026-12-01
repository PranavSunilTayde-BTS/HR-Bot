import json
from types import SimpleNamespace

from fastapi.testclient import TestClient

from app import main
from app import answer as answer_module
from app.config import settings
from app.main import app


class StubRetriever:
    def search(self, question):
        return [
            {
                "text": "Eligible employees receive 20 paid annual leave days.",
                "metadata": {
                    "title": "Leave Policy",
                    "filename": "01_leave_policy.pdf",
                    "page": 1,
                    "section": "Annual Leave",
                },
                "vector_score": 0.8,
                "bm25_score": 1.0,
                "fusion_score": 0.02,
            }
        ]


def test_stream_endpoint_emits_answer_sources_usage_and_done(monkeypatch):
    monkeypatch.setattr(main, "retriever", StubRetriever())
    monkeypatch.setattr(settings, "llm_provider", "none")

    client = TestClient(app)
    try:
        response = client.post(
            "/api/ask/stream",
            json={"question": "How many annual leave days are available?"},
        )
    finally:
        client.close()

    assert response.status_code == 200
    events = [
        json.loads(frame.removeprefix("data: ").strip())
        for frame in response.text.strip().split("\n\n")
    ]
    answer = "".join(event["text"] for event in events if event["type"] == "token")

    assert "20 paid annual leave days" in answer
    assert events[0]["type"] == "metadata"
    assert events[0]["sources"][0]["filename"] == "01_leave_policy.pdf"
    assert next(event for event in events if event["type"] == "usage")["usage"]["total_tokens"] == 0
    assert events[-1]["type"] == "done"


def test_llm_stream_emits_provider_chunks_and_token_usage(monkeypatch):
    class FakeStream:
        def __iter__(self):
            return iter([
                SimpleNamespace(choices=[SimpleNamespace(delta=SimpleNamespace(content="Annual "))], usage=None),
                SimpleNamespace(choices=[SimpleNamespace(delta=SimpleNamespace(content="leave"))], usage=None),
                SimpleNamespace(
                    choices=[],
                    usage=SimpleNamespace(prompt_tokens=10, completion_tokens=2, total_tokens=12),
                ),
            ])

        def close(self):
            pass

    class FakeCompletions:
        def create(self, **kwargs):
            assert kwargs["stream"] is True
            assert kwargs["stream_options"] == {"include_usage": True}
            return FakeStream()

    fake_client = SimpleNamespace(chat=SimpleNamespace(completions=FakeCompletions()))
    monkeypatch.setattr(answer_module, "_client_and_model", lambda: (fake_client, "test-model"))

    events = list(answer_module.stream_llm_answer("What is annual leave?", []))
    answer = "".join(event["text"] for event in events if event["type"] == "token")

    assert answer == "Annual leave"
    assert events[-1] == {
        "type": "usage",
        "usage": {"prompt_tokens": 10, "completion_tokens": 2, "total_tokens": 12},
    }
