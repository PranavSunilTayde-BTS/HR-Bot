from app.chunker import split_text


def test_split_text_has_overlap():
    text = "A sentence with policy details. " * 300
    chunks = split_text(text, 2400, 0.12)
    assert len(chunks) > 1
    first_end_words = set(chunks[0][-300:].split())
    overlap_words = first_end_words.intersection(set(chunks[1][:500].split()))
    assert overlap_words
