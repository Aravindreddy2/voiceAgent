def chunk_text(text: str, max_chars: int = 120):
    """
    Split text into short speakable chunks.
    """
    sentences = text.replace("?", ".").replace("!", ".").split(".")
    chunks = []
    current = ""

    for s in sentences:
        s = s.strip()
        if not s:
            continue

        if len(current) + len(s) < max_chars:
            current += s + ". "
        else:
            chunks.append(current.strip())
            current = s + ". "

    if current:
        chunks.append(current.strip())

    return chunks
