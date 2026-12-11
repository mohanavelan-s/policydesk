"""Split policy markdown into heading-scoped, overlapping word-window chunks."""


def split_sections(markdown: str) -> list[tuple[str, str]]:
    """Group markdown text under its nearest ## heading."""
    sections: list[tuple[str, str]] = []
    heading = "General"
    lines: list[str] = []
    for line in markdown.splitlines():
        if line.startswith("## "):
            body = "\n".join(lines).strip()
            if body:
                sections.append((heading, body))
            heading = line[3:].strip() or "General"
            lines = []
        elif line.startswith("# "):
            continue
        else:
            lines.append(line)
    body = "\n".join(lines).strip()
    if body:
        sections.append((heading, body))
    return sections


def split_words(text: str, max_words: int = 120, overlap: int = 20) -> list[str]:
    """Slice text into overlapping word windows so facts near boundaries stay intact."""
    if max_words <= 0:
        raise ValueError("max_words must be positive")
    if overlap < 0 or overlap >= max_words:
        raise ValueError("overlap must be smaller than max_words")
    words = text.split()
    if not words:
        return []
    pieces: list[str] = []
    start = 0
    step = max_words - overlap
    while start < len(words):
        pieces.append(" ".join(words[start : start + max_words]))
        if start + max_words >= len(words):
            break
        start += step
    return pieces


def chunk_document(markdown: str, max_words: int = 120) -> list[tuple[str, str]]:
    """Return (section, chunk_text) pairs ready for embedding."""
    return [
        (section, piece)
        for section, body in split_sections(markdown)
        for piece in split_words(body, max_words=max_words)
    ]
