from app.chunker import split_text, _table_to_markdown


def test_split_text_has_overlap():
    text = "A sentence with policy details. " * 300
    chunks = split_text(text, 2400, 0.12)
    assert len(chunks) > 1
    first_end_words = set(chunks[0][-300:].split())
    overlap_words = first_end_words.intersection(set(chunks[1][:500].split()))
    assert overlap_words


def test_table_to_markdown_preserves_rows():
    table = _table_to_markdown([
        ["Policy", "Days"],
        ["Annual leave", "20"],
    ])
    assert "[Table]" in table
    assert "Annual leave" in table
    assert "20" in table
