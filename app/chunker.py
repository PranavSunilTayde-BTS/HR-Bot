import re
from pathlib import Path

import fitz


HEADING_RE = re.compile(
    r"^(?:(?:[A-Z][A-Z0-9 &'/-]{2,})|(?:\d+(?:\.\d+)*\.?\s+[A-Z][\w &'/-]+)|(?:[A-Z][\w &'/-]{2,}:))$",
    re.MULTILINE,
)


def _clean(text: str) -> str:
    text = re.sub(r"-\n", "", text)
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def _table_to_markdown(rows: list[list[str | None]]) -> str:
    cleaned = [
        [re.sub(r"\s+", " ", str(cell or "")).strip() for cell in row]
        for row in rows
        if any(cell for cell in row)
    ]
    if not cleaned:
        return ""

    column_count = max(len(row) for row in cleaned)
    cleaned = [row + [""] * (column_count - len(row)) for row in cleaned]

    lines = ["[Table]"]
    lines.append("| " + " | ".join(cleaned[0]) + " |")
    lines.append("| " + " | ".join(["---"] * column_count) + " |")
    for row in cleaned[1:]:
        lines.append("| " + " | ".join(row) + " |")
    return "\n".join(lines)


def _sections_from_pdf(path: Path) -> list[dict]:
    doc = fitz.open(path)
    sections: list[dict] = []
    current = "General Policy Information"

    for page_number in range(doc.page_count):
        page = doc[page_number]
        text = _clean(page.get_text("text"))
        if text:
            lines = text.splitlines()
            page_cursor = ""
            for line in lines:
                candidate = line.strip()
                if candidate and HEADING_RE.match(candidate) and len(candidate) <= 120:
                    current = candidate
                page_cursor += candidate + "\n"
            sections.append({
                "page": page_number + 1,
                "section": current,
                "text": page_cursor.strip(),
                "content_type": "text",
            })

        # Images are intentionally ignored. Native PDF tables are converted to
        # structured Markdown-style text for indexing and retrieval.
        for table in page.find_tables().tables:
            table_text = _table_to_markdown(table.extract())
            if table_text:
                sections.append({
                    "page": page_number + 1,
                    "section": current,
                    "text": table_text,
                    "content_type": "table",
                })

    doc.close()
    return sections


def split_text(text: str, target_chars: int, overlap_ratio: float) -> list[str]:
    if len(text) <= target_chars:
        return [text]

    overlap = int(target_chars * overlap_ratio)
    chunks = []
    start = 0
    while start < len(text):
        end = min(start + target_chars, len(text))
        if end < len(text):
            boundary = text.rfind("\n\n", start + int(target_chars * 0.5), end)
            if boundary == -1:
                boundary = text.rfind(". ", start + int(target_chars * 0.5), end)
            if boundary != -1:
                end = boundary + 1
        chunk = text[start:end].strip()
        if chunk:
            chunks.append(chunk)
        if end >= len(text):
            break
        start = max(start + 1, end - overlap)
    return chunks


def parse_pdfs(policies_dir: str, target_chars: int = 2400, overlap_ratio: float = 0.12) -> list[dict]:
    directory = Path(policies_dir)
    all_chunks = []
    overlap_ratio = min(0.15, max(0.10, overlap_ratio))

    for path in sorted(directory.glob("*.pdf")):
        title = path.stem.replace("_", " ").replace("-", " ").strip()
        for page_part in _sections_from_pdf(path):
            for chunk_index, chunk in enumerate(split_text(page_part["text"], target_chars, overlap_ratio)):
                all_chunks.append({
                    "text": chunk,
                    "metadata": {
                        "title": title,
                        "filename": path.name,
                        "page": page_part["page"],
                        "section": page_part["section"],
                        "content_type": page_part["content_type"],
                        "chunk_index": chunk_index,
                    },
                })
    return all_chunks
