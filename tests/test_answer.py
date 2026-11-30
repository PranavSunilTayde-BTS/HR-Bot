from app.answer import UNAVAILABLE, extractive_answer


def test_extractive_answer_with_no_evidence():
    assert extractive_answer("What is policy?", []) == UNAVAILABLE


def test_extractive_answer_uses_evidence():
    evidence = [{"text": "Annual leave is 20 days.", "metadata": {}}]
    answer = extractive_answer("How much leave?", evidence)
    assert "20 days" in answer
